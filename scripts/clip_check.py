#!/usr/bin/env python3
"""Compare generated clip durations against the shot list slots.

Usage:
    python3 scripts/clip_check.py --plan examples/shot-list-example.csv --clips ./clips
    python3 scripts/clip_check.py --plan list.csv --clips ./clips --tolerance 0.25
    python3 scripts/clip_check.py --plan list.csv --clips ./clips --by order
    python3 scripts/clip_check.py --plan list.csv --durations measured.csv

Clips are matched to shots by filename (shot03.mp4, 03_hand.mp4, 3.mp4) unless
--by order is passed, in which case files are sorted by name and matched in order.

--durations takes a CSV of shot,duration_s read earlier from the real clips, for
auditing an edit whose renders are no longer on disk. It skips ffprobe entirely.

Durations come from ffprobe, never from the file name or the tool's label.
Exit code is 0 when every clip fits, 1 when one does not, 2 when ffprobe is missing.
"""

import argparse
import csv
import os
import re
import shutil
import subprocess
import sys

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}


def plan_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if any((v or "").strip() for v in r.values())]
    plan = []
    for row in rows:
        try:
            plan.append((row["shot"].strip(), float(row["duration_s"])))
        except (KeyError, ValueError):
            raise SystemExit("plan row is not usable: %r" % (row,))
    return plan


def duration_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if (r.get("shot") or "").strip()]
    measured = {}
    for row in rows:
        try:
            measured[row["shot"].strip()] = float(row["duration_s"])
        except (KeyError, ValueError):
            raise SystemExit("duration row is not usable: %r" % (row,))
    return measured


def duration_of(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    return float(result.stdout.strip())


def match_by_name(plan, files):
    found = {}
    for shot, _ in plan:
        pattern = re.compile(r"^(shot[-_]?)?0*%s([-_. ].*)?$" % re.escape(shot), re.IGNORECASE)
        for path in files:
            stem = os.path.splitext(os.path.basename(path))[0]
            if pattern.match(stem):
                found[shot] = path
                break
    return found


def main(argv):
    parser = argparse.ArgumentParser(description="Check clip durations against a shot list.")
    parser.add_argument("--plan", required=True, help="shot list CSV")
    parser.add_argument("--clips", help="folder of rendered clips")
    parser.add_argument("--durations", help="CSV of shot,duration_s measured earlier")
    parser.add_argument("--tolerance", type=float, default=0.2,
                        help="allowed difference in seconds (default 0.2)")
    parser.add_argument("--by", choices=["name", "order"], default="name",
                        help="how to match files to shots (default: name)")
    args = parser.parse_args(argv)

    if not args.clips and not args.durations:
        parser.error("one of --clips or --durations is required")

    plan = plan_rows(args.plan)
    measured = duration_rows(args.durations) if args.durations else None

    mapping = {}
    files = []
    if measured is None:
        if shutil.which("ffprobe") is None:
            print("ffprobe not found. Install ffmpeg to measure clips.")
            return 2
        files = sorted(
            os.path.join(args.clips, name)
            for name in os.listdir(args.clips)
            if os.path.splitext(name)[1].lower() in VIDEO_EXT
        )
        if not files:
            print("no clips found in %s" % args.clips)
            return 1
        if args.by == "order":
            mapping = {shot: files[i] for i, (shot, _) in enumerate(plan) if i < len(files)}
        else:
            mapping = match_by_name(plan, files)

    failures = 0
    print("%-6s %8s %8s %8s  %s" % ("shot", "planned", "actual", "delta", "status"))
    for shot, planned in plan:
        if measured is not None:
            if shot not in measured:
                print("%-6s %8.2f %8s %8s  no measurement" % (shot, planned, "-", "-"))
                failures += 1
                continue
            actual = measured[shot]
        else:
            path = mapping.get(shot)
            if not path:
                print("%-6s %8.2f %8s %8s  missing" % (shot, planned, "-", "-"))
                failures += 1
                continue
            try:
                actual = duration_of(path)
            except RuntimeError as error:
                print("%-6s %8.2f %8s %8s  unreadable (%s)" % (shot, planned, "-", "-", error))
                failures += 1
                continue
        delta = actual - planned
        if delta < -args.tolerance:
            status = "SHORT"
            failures += 1
        elif delta > args.tolerance:
            status = "long, trim in the edit"
        else:
            status = "ok"
        print("%-6s %8.2f %8.2f %+8.2f  %s" % (shot, planned, actual, delta, status))

    if files:
        unused = [p for p in files if p not in set(mapping.values())]
        if unused:
            print("")
            print("not matched to a shot: %s" % ", ".join(os.path.basename(p) for p in unused))

    print("")
    print("%d of %d shots fit" % (len(plan) - failures, len(plan)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
