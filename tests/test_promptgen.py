"""Tests for scripts/promptgen.py."""

import csv
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "promptgen.py")


class PromptgenTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.plan = os.path.join(self.dir.name, "plan.csv")
        with open(self.plan, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["shot", "duration_s", "subject_action", "camera_angle",
                             "camera_height", "lens", "lighting", "movement", "must_keep", "acceptance"])
            writer.writerow(["4", "2.40", "a hand pulls the scoop out",
                             "front, close on the drum", "drum mouth height", "", "warm interior",
                             "scoop out and back", "yes", "the scoop comes out full"])
            writer.writerow(["9", "0.43", "a hand pulls the lever",
                             "", "", "", "", "", "no", "the lever moves"])

    def run_script(self, *extra):
        return subprocess.run([sys.executable, SCRIPT, "--plan", self.plan] + list(extra),
                              capture_output=True, text=True)

    def test_one_shot_prints_both_prompts(self):
        result = self.run_script("--shot", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("**Still**", result.stdout)
        self.assertIn("**Video**", result.stdout)
        self.assertIn("a hand pulls the scoop out", result.stdout)
        self.assertIn("Duration: 2.7s", result.stdout)
        self.assertIn("slot 2.40s", result.stdout)

    def test_missing_columns_fall_back_to_stated_defaults(self):
        result = self.run_script("--shot", "9")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("eye level, front", result.stdout)
        self.assertIn("camera locked off", result.stdout)

    def test_all_writes_one_file_per_shot(self):
        out = os.path.join(self.dir.name, "generated")
        result = self.run_script("--all", "--out", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(os.listdir(out)), ["shot04.md", "shot09.md"])

    def test_unknown_shot_fails(self):
        result = self.run_script("--shot", "77")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not in", result.stdout)

    def test_needs_a_selection(self):
        result = self.run_script()
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
