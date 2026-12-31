#!/usr/bin/env python3
"""Turn a compact plan (stdin or --plan) into a self-contained HTML kit."""
import argparse, html, json, os, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote

for s in (sys.stdout, sys.stdin):
    try: s.reconfigure(encoding="utf-8")
    except Exception: pass

TAG = re.compile(r"\[[^\]]*\]")
RATE = {"vi": 3.9}          # syllables per second between pauses, calm reading
KEYS = ["title", "lang", "voice", "music", "caption"]


def slugify(t):
    t = unicodedata.normalize("NFD", t.replace("đ", "d").replace("Đ", "D"))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40].strip("-") or "video"


def plain(t):
    return re.sub(r"\s+", " ", TAG.sub(" ", t)).strip()


def words(t):
    return len([w for w in plain(t).split() if re.search(r"\w", w)])


def seconds(t, lang):
    p = plain(t)
    ell = len(re.findall(r"…|\.{3}", p))
    p2 = re.sub(r"…|\.{3}", " ", p)
    s = words(t) / RATE.get(lang, 2.9)
    s += 0.55 * ell + 0.45 * len(re.findall(r"[.!?]+", p2)) + 0.18 * len(re.findall(r"[,;:–—]", p2))
    s += sum(0.7 for x in TAG.findall(t) if "pause" in x.lower() or "sigh" in x.lower() or "exhale" in x.lower())
    return round(s, 2)


def parse(txt):
    head, sep, body = txt.replace("\r", "").partition("\n---")
    meta, errs = {}, []
    for line in head.splitlines():
        k, c, v = line.partition(":")
        if c: meta[k.strip().lower()] = v.strip()
    errs += [f"missing header '{k}:'" for k in KEYS if not meta.get(k)]
    if not sep: errs.append("missing '---' line between header and scenes")
    scenes, buf = [], []
    for line in body.splitlines():
        line = line.strip()
        if not line or set(line) == {"-"}: continue
        if line.startswith(">"):
            q = [x.strip() for x in line[1:].split("|") if x.strip()]
            if not buf or not q: errs.append(f"bad scene near: {line[:50]}")
            else: scenes.append({"text": " ".join(buf), "q": q[:2]})
            buf = []
        else: buf.append(line)
    if buf: errs.append(f"no '> query' after: {buf[0][:50]}")
    return meta, scenes, errs


def check(meta, scenes):
    lang, out = meta["lang"].lower()[:2], []
    for s in scenes: s["sec"] = seconds(s["text"], lang)
    total = sum(s["sec"] for s in scenes)
    if total > 57:
        out.append(f"too long (~{total:.0f}s): cut about {int((total - 53) * 3.2)} words")
    if total < 30: out.append(f"too short (~{total:.0f}s): aim for 42-55s")
    if not 5 <= len(scenes) <= 12: out.append(f"{len(scenes)} scenes: use 7-9")
    for i, s in enumerate(scenes, 1):
        if s["sec"] > 10: out.append(f"scene {i} runs ~{s['sec']:.0f}s: split or trim it")
        if any(ord(c) > 127 for q in s["q"] for c in q): out.append(f"scene {i}: Pexels queries must be English")
        if re.search(r"<\s*/?\s*(break|speak|prosody)", s["text"]): out.append(f"scene {i}: remove SSML")
    return total, out


CSS = """
:root{--bg:#f6f3ee;--card:#fff;--ink:#26221c;--mute:#726a5e;--line:#e4ddd2;--acc:#8a4b2a;--on:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#1b1917;--card:#262320;--ink:#efe9e0;--mute:#a89f92;--line:#3a3530;--acc:#e0a07a;--on:#221a14}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:28px 16px 60px}h1{font-size:26px;line-height:1.25;margin:0 0 4px}h2{font-size:19px;margin:34px 0 8px}
p{margin:6px 0}.m{color:var(--mute);font-size:14.5px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:10px 0}
pre{white-space:pre-wrap;word-break:break-word;font:15.5px/1.65 inherit;font-family:inherit;margin:0 0 12px}
button,a.b{display:inline-block;font:600 14.5px/1 inherit;font-family:inherit;padding:11px 14px;border-radius:9px;border:1px solid var(--acc);background:var(--acc);color:var(--on);text-decoration:none;cursor:pointer;margin:4px 6px 4px 0}
a.b.o{background:transparent;color:var(--acc)}.row{display:flex;gap:12px;align-items:flex-start}.n{flex:none;min-width:58px;font-weight:700;color:var(--acc)}
.row div{flex:1;min-width:0}input{width:20px;height:20px;accent-color:var(--acc);flex:none;margin:3px 0 0}ol{padding-left:20px;margin:6px 0}li{margin:5px 0}a{color:var(--acc)}
"""
JS = """
function cp(id,b){var t=document.getElementById(id),s=b.textContent,ok=function(){b.textContent='Đã chép';setTimeout(function(){b.textContent=s},1500)};
var old=function(){var r=document.createRange();r.selectNodeContents(t);var g=getSelection();g.removeAllRanges();g.addRange(r);
try{if(document.execCommand('copy'))ok();else b.textContent='Đã bôi đen, hãy tự chép'}catch(e){b.textContent='Đã bôi đen, hãy tự chép'}};
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t.innerText).then(ok,old);else old()}
"""


def page(meta, scenes, total, slug):
    e = html.escape
    px = lambda q: "https://www.pexels.com/search/videos/" + quote(q) + "/?orientation=portrait"
    tts = "\n\n".join(s["text"] for s in scenes)
    t, rows = 0.0, []
    for i, s in enumerate(scenes, 1):
        alt = f'<a class="b o" target="_blank" rel="noopener" href="{px(s["q"][1])}">Dự phòng: {e(s["q"][1])}</a>' if len(s["q"]) > 1 else ""
        rows.append(f'<label class="card row"><input type="checkbox"><span class="n">{i}.mp4</span><div>'
                    f'<p>{e(plain(s["text"]))}</p><p class="m">Khoảng {t:.0f}–{t + s["sec"]:.0f} giây. Clip nên dài từ {int(s["sec"] + 2)} giây.</p>'
                    f'<a class="b" target="_blank" rel="noopener" href="{px(s["q"][0])}">{e(s["q"][0])}</a>{alt}</div></label>')
        t += s["sec"]
    mus = "".join(f'<a class="b" target="_blank" rel="noopener" href="https://pixabay.com/music/search/{quote(m.strip())}/">Pixabay: {e(m.strip())}</a>'
                  for m in meta["music"].split("|") if m.strip())
    data = json.dumps({"v": 1, "slug": slug, "meta": meta, "total": round(total, 2), "scenes": scenes}, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(meta['title'])}</title><style>{CSS}</style></head><body><main>
<h1>{e(meta['title'])}</h1><p class="m">Ước tính {total:.0f} giây, {len(scenes)} cảnh, khung 9:16. Giữ file này: bước ghép video cần nó.</p>
<h2>1. Giọng đọc (ElevenLabs)</h2>
<div class="card"><pre id="tts">{e(tts)}</pre><button type="button" onclick="cp('tts',this)">Chép prompt TTS</button></div>
<p class="m">Model: Eleven v4 (hoặc v3). Giọng gợi ý: {e(meta['voice'])}. Để Stability ở khoảng giữa; nếu giọng chưa đủ cảm xúc thì giảm một chút. Tạo 2–3 lần rồi chọn bản hay nhất, lưu tên <b>voice.mp3</b>. Gói miễn phí của ElevenLabs không cho dùng thương mại và yêu cầu ghi nguồn elevenlabs.io.</p>
<h2>2. Clip nền (Pexels)</h2>
<p class="m">Mỗi cảnh tải 1 clip dọc, bản HD (khoảng 1080p, không cần 4K, nên dưới 30 MB). Đổi tên theo số cảnh. Nếu không đổi tên, Claude vẫn tự xếp được nhưng tốn hạn mức hơn.</p>
{''.join(rows)}
<h2>3. Nhạc nền</h2>
<div class="card">{mus}<a class="b o" target="_blank" rel="noopener" href="https://mixkit.co/free-stock-music/lo-fi-beats/">Mixkit: lo-fi</a><a class="b o" target="_blank" rel="noopener" href="https://mixkit.co/free-stock-music/chillout/">Mixkit: chillout</a>
<p class="m">Trên Pixabay, chọn bài <b>không có</b> biểu tượng chiếc khiên: khiên nghĩa là bài đã đăng ký Content ID, dễ bị gắn bản quyền. Ưu tiên bài không lời, lưu tên <b>music.mp3</b> và giữ lại link bài nhạc để đối chứng.</p></div>
<h2>4. Ghép video</h2>
<div class="card"><ol><li>Mở một cuộc trò chuyện <b>mới</b> với Claude.</li><li>Đính kèm file này, các clip 1.mp4, 2.mp4…, music.mp3. Kèm voice.mp3 nếu muốn cắt cảnh khớp lời đọc.</li><li>Gửi: <b>ghép video</b>. Muốn tự lồng giọng thì viết thêm: "không trộn giọng".</li></ol></div>
<h2>5. Caption TikTok</h2>
<div class="card"><pre id="cap">{e(meta['caption'])}</pre><button type="button" onclick="cp('cap',this)">Chép caption</button></div>
</main><script type="application/json" id="plan">{data}</script><script>{JS}</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan"); ap.add_argument("--out")
    a = ap.parse_args()
    txt = Path(a.plan).read_text("utf-8") if a.plan else sys.stdin.read()
    plan = Path(a.plan) if a.plan else Path.cwd() / "plan.txt"
    if not a.plan: plan.write_text(txt, "utf-8")
    meta, scenes, errs = parse(txt)
    total = 0
    if not errs and not scenes: errs = ["no scenes"]
    if not errs: total, errs = check(meta, scenes)
    if errs:
        print(f"FIX in {plan}:"); [print(" -", x) for x in errs]; sys.exit(1)
    slug = slugify(meta["title"])
    d = Path(a.out or os.environ.get("KIT_OUT") or ("/mnt/user-data/outputs" if Path("/mnt/user-data").is_dir() else "."))
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"kit_{slug}.html"
    f.write_text(page(meta, scenes, total, slug), "utf-8")
    print(f"OK ~{total:.0f}s, {len(scenes)} scenes, {sum(words(s['text']) for s in scenes)} words -> {f.resolve()}")


if __name__ == "__main__":
    main()
