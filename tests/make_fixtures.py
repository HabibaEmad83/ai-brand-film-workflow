#!/usr/bin/env python3
"""Render placeholder clips that match a shot list, for CI and local checks.

    python3 tests/make_fixtures.py --plan examples/shot-list-example.csv --out /tmp/clips

Each clip is a solid colour of the planned duration, named shotNN.mp4, so
clip_check.py can be exercised end to end without a render.
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys


def main(argv):
    parser = argparse.ArgumentParser(description="Render placeholder clips for a shot list.")
    parser.add_argument("--plan", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    if shutil.which("ffmpeg") is None:
        print("ffmpeg not found.")
        return 2

    os.makedirs(args.out, exist_ok=True)
    with open(args.plan, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if (r.get("shot") or "").strip()]

    for row in rows:
        shot = row["shot"].strip()
        duration = float(row["duration_s"])
        target = os.path.join(args.out, "shot%s.mp4" % shot.zfill(2))
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             "color=c=black:s=320x180:r=25:d=%.2f" % duration, "-y", target],
            check=True, capture_output=True,
        )
        print("wrote %s (%.2fs)" % (target, duration))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
