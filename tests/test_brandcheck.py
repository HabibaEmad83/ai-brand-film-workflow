"""Tests for scripts/brandcheck.py."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "brandcheck.py")

HAVE_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


def make_clip(path, colour):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
         "color=c=0x%s:s=160x90:r=25:d=1" % colour, "-y", path],
        check=True, capture_output=True,
    )


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg is needed for these tests")
class BrandcheckTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.clips = os.path.join(self.dir.name, "clips")
        os.makedirs(self.clips)

    def run_script(self, *extra):
        return subprocess.run(
            [sys.executable, SCRIPT, "--clips", self.clips, "--hex", "6B1F33"] + list(extra),
            capture_output=True, text=True,
        )

    def test_exact_brand_colour_holds(self):
        make_clip(os.path.join(self.clips, "shot01.mp4"), "6B1F33")
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("1 of 1 clips hold", result.stdout)
        self.assertIn("ok", result.stdout)

    def test_a_grade_that_moves_the_colour_is_caught(self):
        make_clip(os.path.join(self.clips, "shot01.mp4"), "F2E9D8")
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("DRIFT", result.stdout)

    def test_tolerance_can_be_widened(self):
        make_clip(os.path.join(self.clips, "shot01.mp4"), "7A2A3C")
        strict = self.run_script("--tolerance", "1")
        loose = self.run_script("--tolerance", "40")
        self.assertEqual(strict.returncode, 1)
        self.assertEqual(loose.returncode, 0)

    def test_empty_folder_fails(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no clips found", result.stdout)

    def test_bad_hex_is_rejected(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--clips", self.clips, "--hex", "nope"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
