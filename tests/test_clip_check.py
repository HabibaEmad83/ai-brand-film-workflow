"""Tests for scripts/clip_check.py."""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "clip_check.py")

HAVE_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def make_clip(path, seconds, size="160x90"):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
         "color=c=black:s=%s:r=25:d=%s" % (size, seconds), "-y", path],
        check=True, capture_output=True,
    )


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg and ffprobe are needed for these tests")
class ClipCheckTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.clips = os.path.join(self.dir.name, "clips")
        os.makedirs(self.clips)
        self.plan = os.path.join(self.dir.name, "plan.csv")
        with open(self.plan, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "duration_s"])
            writer.writerow(["1", "1.0"])
            writer.writerow(["2", "2.0"])

    def run_script(self, *extra, env=None):
        return subprocess.run(
            [sys.executable, SCRIPT, "--plan", self.plan, "--clips", self.clips] + list(extra),
            capture_output=True, text=True, env=env,
        )

    def test_clips_that_fit_pass(self):
        make_clip(os.path.join(self.clips, "shot1.mp4"), 1.0)
        make_clip(os.path.join(self.clips, "shot02.mp4"), 2.0)
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("2 of 2 shots fit", result.stdout)

    def test_missing_clip_fails(self):
        make_clip(os.path.join(self.clips, "shot1.mp4"), 1.0)
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing", result.stdout)
        self.assertIn("1 of 2 shots fit", result.stdout)

    def test_short_clip_fails(self):
        make_clip(os.path.join(self.clips, "shot1.mp4"), 1.0)
        make_clip(os.path.join(self.clips, "shot2.mp4"), 0.5)
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SHORT", result.stdout)

    def test_long_clip_is_flagged_but_passes(self):
        make_clip(os.path.join(self.clips, "shot1.mp4"), 1.0)
        make_clip(os.path.join(self.clips, "shot2.mp4"), 2.6)
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("trim in the edit", result.stdout)

    def test_tolerance_is_honoured(self):
        make_clip(os.path.join(self.clips, "shot1.mp4"), 1.0)
        make_clip(os.path.join(self.clips, "shot2.mp4"), 1.5)
        strict = self.run_script("--tolerance", "0.1")
        loose = self.run_script("--tolerance", "0.6")
        self.assertEqual(strict.returncode, 1)
        self.assertEqual(loose.returncode, 0)

    def test_order_matching(self):
        make_clip(os.path.join(self.clips, "a.mp4"), 1.0)
        make_clip(os.path.join(self.clips, "b.mp4"), 2.0)
        result = self.run_script("--by", "order")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("2 of 2 shots fit", result.stdout)

    def test_empty_folder_fails(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no clips found", result.stdout)

    def test_missing_ffprobe_is_reported(self):
        env = dict(os.environ)
        env["PATH"] = os.path.join(self.dir.name, "empty-bin")
        os.makedirs(env["PATH"], exist_ok=True)
        result = self.run_script(env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("ffprobe not found", result.stdout)


class DurationFileTest(unittest.TestCase):
    """--durations mode: no media files, no ffmpeg needed."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.plan = os.path.join(self.dir.name, "plan.csv")
        with open(self.plan, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "duration_s"])
            writer.writerow(["1", "1.0"])
            writer.writerow(["2", "2.4"])
        self.measured = os.path.join(self.dir.name, "measured.csv")
        with open(self.measured, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "duration_s", "file"])
            writer.writerow(["1", "1.0", "shot01.mp4"])
            writer.writerow(["2", "1.5", "shot02.mp4"])

    def run_script(self, *extra):
        return subprocess.run(
            [sys.executable, SCRIPT, "--plan", self.plan, "--durations", self.measured] + list(extra),
            capture_output=True, text=True,
        )

    def test_short_shot_is_caught_without_media(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SHORT", result.stdout)
        self.assertIn("1 of 2 shots fit", result.stdout)

    def test_missing_measurement_fails(self):
        with open(self.measured, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "duration_s"])
            writer.writerow(["1", "1.0"])
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no measurement", result.stdout)

    def test_loose_tolerance_passes(self):
        result = self.run_script("--tolerance", "1.0")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_requires_clips_or_durations(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--plan", self.plan], capture_output=True, text=True
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--clips or --durations", result.stderr)


if __name__ == "__main__":
    unittest.main()
