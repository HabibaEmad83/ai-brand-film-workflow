"""Tests for scripts/budget.py."""

import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "budget.py")
PLAN = os.path.join(ROOT, "examples", "shot-list-example.csv")


def run(*extra):
    return subprocess.run([sys.executable, SCRIPT, "--plan", PLAN] + list(extra),
                          capture_output=True, text=True)


class BudgetTest(unittest.TestCase):
    def test_counts_and_runtime(self):
        result = run("--rerolls", "2", "--render-minutes", "6")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("shots              8", result.stdout)
        self.assertIn("runtime            9.80s", result.stdout)
        self.assertIn("clips, best case   8", result.stdout)
        self.assertIn("clips, worst case  24", result.stdout)
        self.assertIn("48 to 144 minutes", result.stdout)

    def test_short_slots_are_listed(self):
        result = run("--min-clip", "1.5")
        self.assertIn("slots under 1.5s   6", result.stdout)

    def test_no_rerolls_means_no_spread(self):
        result = run("--rerolls", "0")
        self.assertIn("clips, worst case  8", result.stdout)

    def test_holds_are_named(self):
        result = run()
        self.assertIn("holds (1.5s or more) 2  (4, 8)", result.stdout)


if __name__ == "__main__":
    unittest.main()
