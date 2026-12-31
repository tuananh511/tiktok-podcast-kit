"""Skill 2: ghép thử video thật bằng clip và âm thanh do ffmpeg tự sinh ra."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/tiktok-ghep-video/scripts"))
import make_video  # noqa: E402

FF = make_video.FF = make_video.find_ffmpeg()


def gen(path, source, seconds):
    enc = ["-pix_fmt", "yuv420p", "-preset", "ultrafast"] if path.suffix == ".mp4" else []
    subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", source, "-t", str(seconds), *enc, str(path)], check=True)


class Pure(unittest.TestCase):
    def test_scene_number_from_file_name(self):
        for name, want in {"1.mp4": 1, "02.mp4": 2, "canh 3.mp4": 3, "cảnh_4.mp4": 4, "a1b2c3d4-5.mp4": 5, "6 (1).mp4": 6,
                           "4k-rain.mp4": None, "12345-hd_1080_1920.mp4": None, "pexels-anna-7.mp4": None, "99.mp4": None}.items():
            self.assertEqual(make_video.scene_no(name, 9), want, name)

    def test_cuts_snap_to_pauses(self):
        ends = make_video.cuts([5, 5, 5], 15.5, (15.0, [(4.2, 4.8), (10.6, 11.2)]), 0.25, 1.0)
        self.assertAlmostEqual(ends[0], 4.75, 2)
        self.assertAlmostEqual(ends[1], 11.15, 2)
        self.assertEqual(ends[2], 15.5)


class Render(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        up = cls.up = cls.d / "up"
        up.mkdir()
        gen(up / "1.mp4", "testsrc2=s=540x960:r=25", 4)       # dọc
        gen(up / "2.mp4", "testsrc=s=960x540:r=30", 4)        # ngang
        gen(up / "3.mp4", "testsrc=s=540x960:r=30", 1)        # quá ngắn
        gen(up / "music.mp3", "sine=f=220", 5)                # ngắn hơn video, phải lặp
        kit = {"v": 1, "slug": "thu", "meta": {}, "total": 7.5, "scenes": [{"text": "", "q": ["x"], "sec": 2.5}] * 3}
        (up / "kit_thu.html").write_text(f'<script type="application/json" id="plan">{json.dumps(kit)}</script>', "utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_script(self, *args, src=None):
        r = subprocess.run([sys.executable, make_video.__file__, "--in", str(src or self.up), "--out", str(self.d / "out"), *args],
                           cwd=self.d, capture_output=True, text=True, encoding="utf-8")
        return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr

    def test_1_interrupted_then_continued(self):
        self.assertTrue(self.run_script("--budget", "0").startswith("PARTIAL"))
        self.assertRegex(self.run_script(), r"^DONE 8\.6s 1080x1920")
        info = make_video.probe(self.d / "out/tiktok_thu.mp4")
        self.assertEqual(info["wh"], (1080, 1920))
        self.assertTrue(info["audio"])

    def test_2_voice_sets_the_length(self):
        gen(self.up / "voice.mp3", "sine=f=180", 6)
        try:
            self.assertRegex(self.run_script("--no-voice-mix"), r"^DONE 7\.[34]s")
        finally:
            (self.up / "voice.mp3").unlink()

    def test_3_unnumbered_clips_ask_for_order(self):
        loose = self.d / "loose"
        loose.mkdir()
        for p in self.up.iterdir():
            (loose / (f"pexels-abc-{p.name}" if p.suffix == ".mp4" else p.name)).write_bytes(p.read_bytes())
        line = self.run_script(src=loose)
        self.assertTrue(line.startswith("ORDER"), line)
        self.assertTrue(Path(re.search(r": (\S.*sheet\.jpg)$", line)[1]).is_file())
        self.assertTrue(self.run_script("--order", "1=B,2=A,3=A", src=loose).startswith("DONE"))

    def test_4_missing_clips_stop_clearly(self):
        empty = self.d / "empty"
        empty.mkdir()
        self.assertTrue(self.run_script(src=empty).startswith("STOP"))


if __name__ == "__main__":
    unittest.main()
