"""Tests for scripts/shotlist.py."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "shotlist.py")

COLUMNS = [
    "shot", "duration_s", "subject_action", "camera_angle", "camera_height",
    "lens", "lighting", "movement", "must_keep", "acceptance",
]


def good_row(shot="1", duration="1.0", **overrides):
    row = {
        "shot": shot,
        "duration_s": duration,
        "subject_action": "hands open the sack",
        "camera_angle": "front, slightly above",
        "camera_height": "counter height",
        "lens": "tight, 50mm look",
        "lighting": "warm daylight from the left",
        "movement": "camera locked off",
        "must_keep": "no",
        "acceptance": "the print stays sharp",
    }
    row.update(overrides)
    return row


class ShotlistTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, rows, columns=COLUMNS):
        path = os.path.join(self.dir.name, "list.csv")
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in columns})
        return path

    def run_script(self, path, *extra):
        return subprocess.run(
            [sys.executable, SCRIPT, "stats", path] + list(extra),
            capture_output=True, text=True,
        )

    def test_valid_list_passes_and_reports_rhythm(self):
        path = self.write([good_row("1", "0.5"), good_row("2", "2.4", must_keep="yes")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("shot list is usable", result.stdout)
        self.assertIn("shots        2", result.stdout)
        self.assertIn("total        2.90s", result.stdout)
        self.assertIn("must keep    2", result.stdout)

    def test_missing_column_fails(self):
        columns = [c for c in COLUMNS if c != "acceptance"]
        path = self.write([good_row()], columns=columns)
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing columns: acceptance", result.stdout)

    def test_duplicate_shot_number_fails(self):
        path = self.write([good_row("1"), good_row("1")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate shot number 1", result.stdout)

    def test_non_numeric_duration_fails(self):
        path = self.write([good_row("1", "one second")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duration_s must be a positive number", result.stdout)

    def test_zero_duration_fails(self):
        path = self.write([good_row("1", "0")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duration_s must be a positive number", result.stdout)

    def test_empty_camera_height_fails(self):
        path = self.write([good_row(camera_height="")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("camera_height is empty", result.stdout)

    def test_unknown_must_keep_value_fails(self):
        path = self.write([good_row(must_keep="maybe")])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("must_keep should be yes or no", result.stdout)

    def test_empty_file_fails(self):
        path = self.write([])
        result = self.run_script(path)
        self.assertEqual(result.returncode, 1)
        self.assertIn("no shot rows", result.stdout)

    def test_json_output_is_machine_readable(self):
        path = self.write([good_row("1", "1.0"), good_row("2", "1.5", must_keep="yes")])
        result = self.run_script(path, "--json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["problems"], [])
        self.assertEqual(payload["summary"]["shots"], 2)
        self.assertEqual(payload["summary"]["total_s"], 2.5)
        self.assertEqual(payload["summary"]["must_keep"], ["2"])


if __name__ == "__main__":
    unittest.main()
