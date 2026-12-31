#!/usr/bin/env python3
"""Assemble a 1080x1920 video from numbered clips + music, following kit_*.html. Resumable."""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time, zipfile
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

W, H, FPS, CAP = 1080, 1920, 30, 60.0
VID = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
AUD = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
T0 = time.time()


def stop(m): print("STOP " + m); sys.exit(2)


def find_ffmpeg():
    x = shutil.which("ffmpeg")
    if x: return x
    for attempt in (0, 1):
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            if attempt: break
            for extra in ([], ["--break-system-packages"]):
                if subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg", *extra],
                                  capture_output=True).returncode == 0: break
    stop("ffmpeg is not available and could not be installed (turn on internet access for file creation).")


def ff(*a, ok=True):
    r = subprocess.run([FF, "-hide_banner", "-nostdin", "-y", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if ok and r.returncode:
        print("\n".join(r.stderr.strip().splitlines()[-6:])); stop("ffmpeg failed, see the lines above.")
    return r.stderr


def probe(p):
    s = ff("-i", p, ok=False)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", s)
    v = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", s)
    return {"dur": int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0,
            "wh": (int(v[1]), int(v[2])) if v else None, "audio": "Audio:" in s}


def clean(name): return re.sub(r"^[0-9a-f]{8}-", "", Path(name).name)


def scene_no(name, n):
    m = re.match(r"(?:c[aả]nh|scene|clip|video)?[\s_\-.(]*0*(\d{1,2})(?![0-9A-Za-z])", clean(name).rsplit(".", 1)[0], re.I)
    return int(m[1]) if m and 1 <= int(m[1]) <= n else None


def collect(dirs, work):
    files = []
    for d in dirs:
        d = Path(d)
        if d.is_dir(): files += [p for p in d.iterdir() if p.is_file()]
        elif d.is_file(): files.append(d)
    for z in [p for p in files if p.suffix.lower() == ".zip"]:
        out = work / "zip" / hashlib.md5(f"{z}{z.stat().st_size}".encode()).hexdigest()[:8]
        out.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(z) as zf:
                for i in zf.infolist():
                    nm = Path(i.filename.replace("\\", "/")).name
                    if Path(nm).suffix.lower() in VID | AUD | {".html"} and not nm.startswith("."):
                        t = out / nm
                        if not t.exists() or t.stat().st_size != i.file_size:
                            with zf.open(i) as s, open(t, "wb") as o: shutil.copyfileobj(s, o)
                        files.append(t)
        except zipfile.BadZipFile: print("NOTE skipped unreadable zip", z.name)
    seen, out = set(), []
    for p in files:
        k = str(p.resolve())
        if k not in seen and not p.name.startswith(("tiktok_", "sheet")): seen.add(k); out.append(p)
    return sorted(out, key=lambda p: p.stat().st_mtime)


def read_kit(files, given):
    c = [Path(given)] if given else [p for p in files if p.suffix.lower() in (".html", ".htm")][::-1]
    for p in c:
        m = re.search(r'id="plan">(.*?)</script>', p.read_text("utf-8", "replace"), re.S)
        if m:
            try: return json.loads(m[1]), p
            except ValueError: pass
    return None, None


def split_audio(auds, a):
    voice = Path(a.voice) if a.voice else None
    music = Path(a.music) if a.music else None
    rest = [p for p in auds if p not in (voice, music)][::-1]
    isv = lambda p: re.search(r"voice|giong|giọng|tts|eleven", clean(p.name), re.I)
    if not voice: voice = next((p for p in rest if isv(p)), None)
    if not music: music = next((p for p in rest if p != voice and not isv(p)), None)
    return voice, music


def silences(p):
    s = ff("-i", p, "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-")
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", s)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", s)]
    return list(zip(st, en))


def lufs(p, start=0, dur=60):
    s = ff("-ss", start, "-t", dur, "-i", p, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-")
    m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+|-inf)"', s)
    return float(m[1]) if m and m[1] != "-inf" else -70.0


def cuts(weights, total, voice, lead, tempo):
    """Scene end times in seconds. Snap to real pauses when a voice file is present."""
    n, acc, ends = len(weights), 0.0, []
    sw = sum(weights)
    if not voice:
        for w in weights: acc += w; ends.append(acc / sw * total)
        return ends
    dur, sil = voice
    s0 = next((e for s, e in sil if s <= 0.05), 0.0)
    s1 = next((s for s, e in sil if e >= dur - 0.08), dur)
    gaps = [((s + e) / 2, e - s) for s, e in sil if s > s0 + 0.5 and e < s1 - 0.3]
    prev = 0.0
    for i, w in enumerate(weights[:-1]):
        acc += w
        x = s0 + acc / sw * (s1 - s0)
        near = [(abs(g - x) - 1.2 * min(l, 1.0), g) for g, l in gaps if abs(g - x) < 1.6 and lead + g / tempo > prev + 1.5]
        t = lead + (min(near)[1] if near else x) / tempo
        prev = max(t, prev + 1.0); ends.append(prev)
    return ends + [total]


def fit_filter(fit, look):
    if fit == "blur":
        f = (f"split[a][b];[a]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},boxblur=12:2,scale={W}:{H}[bg];"
             f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else: f = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}"
    f += ",setsar=1"
    if look == "soft": f += ",format=yuv420p,lutyuv=y='clip(16+(val-16)*1.03-3,16,235)':u='128+(val-128)*0.9-1.5':v='128+(val-128)*0.9+1.5',vignette=PI/7"
    return f + ",format=yuv420p"


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "3300k", "-bufsize", "6600k", "-g", "60",
       "-pix_fmt", "yuv420p", "-video_track_timescale", "30000", "-an"]


def main():
    global FF
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="ins", action="append", default=[])
    for x in ("--kit", "--voice", "--music", "--order", "--out"): ap.add_argument(x)
    ap.add_argument("--total", type=float); ap.add_argument("--fade", type=float, default=0.5)
    ap.add_argument("--music-lufs", type=float, default=-26); ap.add_argument("--music-start", type=float, default=0)
    ap.add_argument("--fit", choices=["crop", "blur"], default="crop"); ap.add_argument("--look", choices=["soft", "none"], default="soft")
    ap.add_argument("--no-voice-mix", action="store_true"); ap.add_argument("--budget", type=float, default=75)
    a = ap.parse_args()
    FF = find_ffmpeg()
    root = Path("ghep_work").resolve(); root.mkdir(exist_ok=True)
    base = Path("/mnt/user-data")
    files = collect(a.ins or [base / "uploads", "uploads", ".", base / "outputs"], root)
    kit, kp = read_kit(files, a.kit)
    vids = [p for p in files if p.suffix.lower() in VID]
    if not vids: stop("no video clips found. Attach the kit, the clips and the music.")
    voice, music = split_audio([p for p in files if p.suffix.lower() in AUD], a)
    if kit: scenes, slug = kit["scenes"], re.sub(r"[^a-z0-9-]", "", kit["slug"]) or "video"
    else:
        print("NOTE no kit file: every clip gets equal time, in name order")
        vids.sort(key=lambda p: (scene_no(p.name, 99) or 99, clean(p.name)))
        scenes, slug = [{"text": "", "sec": 5.0} for _ in vids], "video"
    n = len(scenes)
    if n * 1.5 > CAP: stop(f"{n} clips is too many for one minute; use at most 20.")

    # --- which clip plays in which scene
    pick = {}
    if a.order:
        abc = sorted(vids, key=lambda p: str(p))
        for part in a.order.split(","):
            k, _, v = part.partition("=")
            i = ord(v.strip().upper()[:1] or "?") - 65
            if not k.strip().isdigit() or not 0 <= i < len(abc): stop(f"bad --order item '{part}'")
            pick[int(k)] = abc[i]
    elif not kit: pick = {i + 1: p for i, p in enumerate(vids)}
    else:
        for p in vids:                      # newest file wins for the same number
            k = scene_no(p.name, n)
            if k: pick[k] = p
        loose = [p for p in vids if p not in pick.values() and not scene_no(p.name, n)]
        if loose and len(pick) < n:
            abc = sorted(vids, key=lambda p: str(p))[:26]
            th = root / "th"; shutil.rmtree(th, ignore_errors=True); th.mkdir()
            font = next(iter(glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True)), None)
            for i, p in enumerate(abc):
                lab = f",drawtext=fontfile={font}:text={chr(65 + i)}:x=8:y=6:fontsize=44:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6" if font else ""
                ff("-ss", probe(p)["dur"] * 0.4, "-i", p, "-frames:v", 1, "-vf", f"scale=180:320:force_original_aspect_ratio=increase,crop=180:320{lab}", th / f"{i:02d}.jpg")
            cols = min(5, len(abc)); rows = -(-len(abc) // cols)
            sheet = root / "sheet.jpg"
            ff("-framerate", 1, "-i", th / "%02d.jpg", "-frames:v", 1, "-vf", f"tile={cols}x{rows}:padding=4", sheet)
            for i, s in enumerate(scenes, 1):
                num = f" (already {clean(pick[i].name)})" if i in pick else ""
                print(f"{i}: {s['q'][0]}{num}")
            print("letters:", ", ".join(f"{chr(65 + i)}={clean(p.name)[:28]}" for i, p in enumerate(abc)))
            print(f"ORDER needed. Contact sheet, A onward left to right: {sheet}"); sys.exit(3)
    if not pick: stop("could not match any clip to a scene.")
    miss = [i for i in range(1, n + 1) if i not in pick]
    for i in miss: pick[i] = pick[min((k for k in pick if k not in miss), key=lambda k: abs(k - i))]
    if miss: print("NOTE no clip for scene " + ", ".join(map(str, miss)) + ": reused the nearest clip")

    # --- timing
    lead, tail, tempo, vinfo = 0.25, 1.1, 1.0, None
    if voice:
        vd = probe(voice)["dur"]
        if vd < 3: stop("the voice file is empty or unreadable.")
        if vd + lead + 0.3 > CAP:
            tempo = vd / (CAP - lead - 0.35)
            if tempo > 1.15: stop(f"the voice is {vd:.0f}s; it must be under about 68s to fit one minute. Shorten the script.")
            if a.no_voice_mix: print(f"NOTE voice is {vd:.0f}s: speed it up {tempo:.2f}x when you add it")
            else: print(f"NOTE voice sped up {tempo:.2f}x to fit 60s")
        total = min(CAP, lead + vd / tempo + tail)
        vinfo = (vd, silences(voice))
    else: total = min(CAP, a.total or sum(s["sec"] for s in scenes) + tail)
    ends = [round(e * FPS) for e in cuts([s["sec"] for s in scenes], total, vinfo, lead, tempo)]
    starts = [0] + ends[:-1]
    frames = [e - s for s, e in zip(starts, ends)]
    if min(frames) < 12: stop("scenes came out too short; check that the voice matches this kit.")
    X = min(int(a.fade * FPS), min(frames) // 2)

    # --- source window for each scene
    info = {p: probe(p) for p in set(pick.values())}
    bad = [clean(p.name) for p, i in info.items() if i["dur"] < 0.5 or not i["wh"]]
    if bad: stop("unreadable clip: " + ", ".join(bad))
    uses, win = {}, {}
    for i in range(1, n + 1): uses.setdefault(pick[i], []).append(i)
    for p, idx in uses.items():
        need = {i: (frames[i - 1] + (X if i < n else 0)) / FPS + 0.1 for i in idx}
        src, dur = p, info[p]["dur"] - 0.1
        longest = max(need.values())
        if dur < longest * 0.65:            # very short clip: play it forward then backward
            src = root / f"pp_{hashlib.md5(f'{p}{p.stat().st_size}{p.stat().st_mtime}'.encode()).hexdigest()[:10]}.mp4"
            if not src.exists():
                t = src.with_name("tmp_" + src.name)
                ff("-t", 8, "-i", p, "-filter_complex", f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[v]",
                   "-map", "[v]", *ENC, t); t.replace(src)
            dur = probe(src)["dur"] - 0.1
            print(f"NOTE {clean(p.name)} is very short: looped forward and back")
        for j, i in enumerate(idx):
            sp = max(0.5, min(1.0, dur / need[i]))
            room = max(0.0, dur - need[i] * sp)
            win[i] = (src, room * (j / (len(idx) - 1) if len(idx) > 1 else 0.35), sp)

    # --- render one chunk per scene; the crossfade lives at the head of each chunk
    d = root / slug; d.mkdir(exist_ok=True)
    fx, chunks = fit_filter(a.fit, a.look), []
    for i in range(1, n + 1):
        src, ss, sp = win[i]; N = frames[i - 1]
        parts = [str(src), src.stat().st_size, int(src.stat().st_mtime), ss, sp, N, X, fx, i == n]
        if i > 1 and X: q, qs, qp = win[i - 1]; parts += [str(q), q.stat().st_size, int(q.stat().st_mtime), qs, qp, frames[i - 2]]
        out = d / f"{i:02d}_{hashlib.md5(json.dumps(parts).encode()).hexdigest()[:10]}.mp4"
        chunks.append(out)
        if out.exists(): continue
        if time.time() - T0 > a.budget:
            print(f"PARTIAL {i - 1}/{n} scenes ready. Run the same command again."); sys.exit(4)
        norm = lambda s: f"setpts=(PTS-STARTPTS)/{s:.5f},fps={FPS},{fx},settb=1/{FPS},tpad=stop_mode=clone:stop_duration=2"
        end = f",fade=t=out:st={N / FPS - 0.6:.3f}:d=0.6" if i == n else ""
        tmp = d / f"tmp_{i:02d}.mp4"
        if i > 1 and X:
            q, qs, qp = win[i - 1]
            ff("-ss", f"{qs + frames[i - 2] / FPS * qp:.3f}", "-t", f"{X / FPS * qp + 0.3:.3f}", "-i", q,
               "-ss", f"{ss:.3f}", "-t", f"{N / FPS * sp + 0.3:.3f}", "-i", src, "-filter_complex",
               f"[0:v]{norm(qp)}[p];[1:v]{norm(sp)}[c];[p][c]xfade=transition=fade:duration={X / FPS:.4f}:offset=0{end}[v]",
               "-map", "[v]", "-frames:v", N, *ENC, tmp)
        else:
            ff("-ss", f"{ss:.3f}", "-t", f"{N / FPS * sp + 0.3:.3f}", "-i", src, "-filter_complex", f"[0:v]{norm(sp)}{end}[v]", "-map", "[v]", "-frames:v", N, *ENC, tmp)
        tmp.replace(out)
    for old in d.glob("*.mp4"):
        if old not in chunks and time.time() - old.stat().st_mtime > 7200: old.unlink()

    # --- join and mix
    lst = d / "list.txt"; lst.write_text("".join(f"file '{c.name}'\n" for c in chunks), "utf-8")
    odir = Path(a.out or (base / "outputs" if base.is_dir() else ".")); odir.mkdir(parents=True, exist_ok=True)
    out = odir / f"tiktok_{slug}.mp4"; tmp = d / "tmp_final.mp4"
    T = ends[-1] / FPS
    mix = voice if voice and not a.no_voice_mix else None
    inp, fc, k = ["-f", "concat", "-safe", 0, "-i", lst], [], 1
    if music:
        mi = probe(music)
        if mi["dur"] < 1: stop("the music file is unreadable.")
        ms = a.music_start if a.music_start < mi["dur"] - 5 else 0
        g = max(-40, min(20, a.music_lufs - lufs(music, ms, T)))
        inp += ["-stream_loop", -1, "-ss", ms, "-i", music]
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T:.3f},asetpts=PTS-STARTPTS,volume={g:.2f}dB,afade=t=in:d=0.8,afade=t=out:st={max(0, T - 2.5):.3f}:d=2.5[m]"); k += 1
    if mix:
        g = max(-20, min(20, -15 - lufs(mix, 0, 90)))
        inp += ["-i", mix]
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={tempo:.4f},volume={g:.2f}dB,adelay={int(lead * 1000)}:all=1,apad,atrim=0:{T:.3f}[v0]")
        if music:
            fc.append("[v0]asplit[v1][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[md];[md][v1]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=0[a]")
        else: fc.append("[v0]alimiter=limit=0.89:level=0[a]")
    elif music: fc.append("[m]alimiter=limit=0.89:level=0[a]")
    aud = ["-filter_complex", ";".join(fc), "-map", "[a]", "-c:a", "aac", "-b:a", "160k", "-ar", 48000] if fc else []
    ff(*inp, "-map", "0:v", *aud, "-c:v", "copy", "-t", f"{T:.3f}", "-movflags", "+faststart", tmp)
    chk = probe(tmp)
    if chk["wh"] != (W, H) or abs(chk["dur"] - T) > 0.4 or (fc and not chk["audio"]): stop(f"check failed: {chk}")
    shutil.move(str(tmp), str(out))
    if not music: print("NOTE no music file found, so the video has no music")
    land = [clean(p.name) for p, x in info.items() if x["wh"][0] > x["wh"][1] * 1.2]
    if land and a.fit == "crop": print("NOTE possibly landscape, cropped to the centre: " + ", ".join(land))
    low = [clean(p.name) for p, x in info.items() if min(x["wh"]) < 700]
    if low: print("NOTE low resolution, may look soft: " + ", ".join(low))
    print(f"music={clean(music.name) if music else '-'} voice={(clean(voice.name) + (' (mixed)' if mix else ' (timing only)')) if voice else '-'} cuts={[round(e / FPS, 1) for e in ends]}")
    print(f"DONE {chk['dur']:.1f}s 1080x1920 {out.stat().st_size / 1e6:.1f}MB -> {out.resolve()}")


if __name__ == "__main__":
    main()
