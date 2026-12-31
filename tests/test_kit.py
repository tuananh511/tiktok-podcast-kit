"""Skill 1: đọc kịch bản, ước tính thời lượng, tạo kit."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "skills/tiktok-kich-ban/scripts"), str(ROOT / "skills/tiktok-ghep-video/scripts")]
import build_kit  # noqa: E402
import make_video  # noqa: E402

PLAN = (ROOT / "examples/plan.txt").read_text("utf-8")


class Kit(unittest.TestCase):
    def test_example_is_valid(self):
        meta, scenes, errs = build_kit.parse(PLAN)
        total, problems = build_kit.check(meta, scenes)
        self.assertEqual((errs, problems), ([], []))
        self.assertTrue(40 <= total <= 57, total)

    def test_tags_are_not_counted_as_words(self):
        self.assertEqual(build_kit.words("[softly] Xin chào [pause] bạn…"), 3)

    def test_problems_are_reported(self):
        meta, scenes, _ = build_kit.parse(PLAN)
        long = [dict(s, text=s["text"] * 2) for s in scenes]
        self.assertTrue(any("too long" in e for e in build_kit.check(meta, long)[1]))
        scenes[0]["q"] = ["cô gái buồn"]
        scenes[1]["text"] += ' <break time="1s"/>'
        text = " ".join(build_kit.check(meta, scenes)[1])
        self.assertIn("English", text)
        self.assertIn("SSML", text)
        self.assertTrue(build_kit.parse("title: x\n---\nabc\n")[2])

    def test_step_2_can_read_the_kit(self):
        """Hợp đồng giữa hai skill: khối JSON id="plan" trong file HTML."""
        meta, scenes, _ = build_kit.parse(PLAN)
        scenes[0]["text"] += " </script><b>"
        total, _ = build_kit.check(meta, scenes)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "kit_x.html"
            f.write_text(build_kit.page(meta, scenes, total, "x"), "utf-8")
            kit, path = make_video.read_kit([f], None)
        self.assertEqual(path, f)
        self.assertEqual(kit["v"], 1)
        self.assertEqual(kit["scenes"], scenes)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, build_kit.__file__, "--out", d], input=PLAN, cwd=d,
                               capture_output=True, text=True, encoding="utf-8")
            self.assertTrue(r.stdout.startswith("OK"), r.stdout + r.stderr)
            self.assertTrue(list(Path(d).glob("kit_*.html")))


if __name__ == "__main__":
    unittest.main()
