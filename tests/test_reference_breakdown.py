"""Tests for scripts/reference_breakdown.py."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "reference_breakdown.py")

HAVE_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg and ffprobe are needed for these tests")
class ReferenceBreakdownTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def build(self, colours=("red", "blue", "green", "white"), seconds=1):
        path = os.path.join(self.dir.name, "reference.mp4")
        inputs = []
        for colour in colours:
            inputs += ["-f", "lavfi", "-i", "color=c=%s:s=160x90:r=25:d=%s" % (colour, seconds)]
        filters = "".join("[%d:v]" % i for i in range(len(colours)))
        filters += "concat=n=%d:v=1:a=0" % len(colours)
        subprocess.run(
            ["ffmpeg", "-v", "error"] + inputs + ["-filter_complex", filters, "-y", path],
            check=True, capture_output=True,
        )
        return path

    def run_script(self, path, *extra):
        return subprocess.run(
            [sys.executable, SCRIPT, path] + list(extra), capture_output=True, text=True
        )

    def test_reports_stream_info_and_cuts(self):
        path = self.build()
        result = self.run_script(path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("fps         25.0", result.stdout)
        self.assertIn("duration    4.00s", result.stdout)
        self.assertIn("cuts        3 (shot count 4)", result.stdout)
        self.assertIn("average     1.00s", result.stdout)

    def test_high_threshold_finds_fewer_cuts(self):
        path = self.build()
        default = self.run_script(path)
        strict = self.run_script(path, "--threshold", "0.99")
        self.assertEqual(strict.returncode, 0)
        default_cuts = int(default.stdout.split("cuts        ")[1].split(" ")[0])
        strict_cuts = int(strict.stdout.split("cuts        ")[1].split(" ")[0])
        self.assertLess(strict_cuts, default_cuts)

    def test_threshold_above_one_finds_no_cuts(self):
        path = self.build()
        result = self.run_script(path, "--threshold", "1.5")
        self.assertEqual(result.returncode, 0)
        self.assertIn("no cuts found", result.stdout)

    def test_fps_override(self):
        path = self.build()
        result = self.run_script(path, "--fps", "30")
        self.assertIn("fps         30.0", result.stdout)

    def test_missing_file_is_reported(self):
        result = self.run_script(os.path.join(self.dir.name, "nope.mp4"))
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr.strip())


if __name__ == "__main__":
    unittest.main()
