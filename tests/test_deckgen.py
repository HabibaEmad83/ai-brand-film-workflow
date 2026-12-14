"""Tests for scripts/deckgen.py."""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "deckgen.py")
PLAN = os.path.join(ROOT, "examples", "shot-list-example.csv")


class DeckgenTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.out = os.path.join(self.dir.name, "deck.html")

    def build(self, *extra):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--plan", PLAN, "--out", self.out] + list(extra),
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with open(self.out, encoding="utf-8") as handle:
            return handle.read()

    def test_one_slide_per_shot_plus_title_and_rhythm(self):
        page = self.build("--title", "Test film")
        self.assertEqual(page.count('class="slide'), 10)  # title + 8 shots + rhythm
        self.assertIn("Test film", page)

    def test_palette_is_the_documented_one(self):
        page = self.build()
        for colour in ("#F4EFEC", "#111827", "#345EB2", "#E94E2A", "#EC881B"):
            self.assertIn(colour, page)

    def test_slide_carries_the_brief_fields(self):
        page = self.build()
        self.assertIn("0.80s", page)
        self.assertIn("paddle turns once", page)
        self.assertIn("approved still goes here", page)

    def test_print_css_targets_1920_by_1080(self):
        page = self.build()
        self.assertIn("size: 1920px 1080px", page)


if __name__ == "__main__":
    unittest.main()
