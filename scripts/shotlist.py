#!/usr/bin/env python3
"""Validate a shot list CSV and print its rhythm.

Usage:
    python3 scripts/shotlist.py examples/shot-list-example.csv
    python3 scripts/shotlist.py stats examples/shot-list-example.csv
    python3 scripts/shotlist.py --json examples/shot-list-example.csv

Exit code is 0 when the list is usable, 1 when it is not.
"""

import argparse
import csv
import json
import statistics
import sys

REQUIRED = [
    "shot",
    "duration_s",
    "subject_action",
    "camera_angle",
    "camera_height",
    "lens",
    "lighting",
    "movement",
    "must_keep",
    "acceptance",
]

TRUTHY = {"yes", "y", "true", "1"}
FALSY = {"no", "n", "false", "0"}


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = [row for row in reader if any((v or "").strip() for v in row.values())]
        return reader.fieldnames or [], rows


def validate(fieldnames, rows):
    problems = []
    missing = [c for c in REQUIRED if c not in fieldnames]
    if missing:
        problems.append("missing columns: " + ", ".join(missing))
    if not rows:
        problems.append("no shot rows")

    seen = set()
    for line, row in enumerate(rows, start=2):
        shot = (row.get("shot") or "").strip()
        if not shot:
            problems.append("line %d: empty shot number" % line)
        elif shot in seen:
            problems.append("line %d: duplicate shot number %s" % (line, shot))
        seen.add(shot)

        raw = (row.get("duration_s") or "").strip()
        try:
            if float(raw) <= 0:
                raise ValueError
        except ValueError:
            problems.append("line %d: duration_s must be a positive number, got %r" % (line, raw))

        for column in ("subject_action", "camera_angle", "camera_height", "acceptance"):
            if not (row.get(column) or "").strip():
                problems.append("line %d: %s is empty" % (line, column))

        flag = (row.get("must_keep") or "").strip().lower()
        if flag and flag not in TRUTHY | FALSY:
            problems.append("line %d: must_keep should be yes or no, got %r" % (line, flag))
    return problems


def durations(rows):
    out = []
    for row in rows:
        try:
            out.append((row.get("shot", "").strip(), float((row.get("duration_s") or "").strip())))
        except ValueError:
            continue
    return out


def summarise(rows):
    pairs = durations(rows)
    if not pairs:
        return None
    values = [d for _, d in pairs]
    shortest = min(pairs, key=lambda p: p[1])
    longest = max(pairs, key=lambda p: p[1])
    holds = [p for p in pairs if p[1] >= 1.5]
    fast = [p for p in pairs if p[1] < 0.6]
    must_keep = [
        row.get("shot", "").strip()
        for row in rows
        if (row.get("must_keep") or "").strip().lower() in TRUTHY
    ]
    return {
        "shots": len(values),
        "total_s": round(sum(values), 2),
        "mean_s": round(statistics.mean(values), 2),
        "median_s": round(statistics.median(values), 2),
        "shortest": {"shot": shortest[0], "duration_s": shortest[1]},
        "longest": {"shot": longest[0], "duration_s": longest[1]},
        "holds": [p[0] for p in holds],
        "fast_cuts": [p[0] for p in fast],
        "must_keep": must_keep,
    }


def main(argv):
    parser = argparse.ArgumentParser(description="Validate a shot list and print its rhythm.")
    parser.add_argument("command", nargs="?", default="stats", choices=["stats", "check"],
                        help="stats prints the rhythm, check only validates (default: stats)")
    parser.add_argument("path", help="shot list CSV")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)

    fieldnames, rows = load(args.path)
    problems = validate(fieldnames, rows)
    summary = summarise(rows)

    if args.json:
        print(json.dumps({"path": args.path, "problems": problems, "summary": summary}, indent=2))
    else:
        if problems:
            print("problems (%d):" % len(problems))
            for problem in problems:
                print("  - " + problem)
        else:
            print("shot list is usable: %s" % args.path)
        if summary and args.command == "stats":
            print("")
            print("shots        %d" % summary["shots"])
            print("total        %.2fs" % summary["total_s"])
            print("mean cut     %.2fs" % summary["mean_s"])
            print("median cut   %.2fs" % summary["median_s"])
            print("shortest     shot %s at %.2fs" % (summary["shortest"]["shot"], summary["shortest"]["duration_s"]))
            print("longest      shot %s at %.2fs" % (summary["longest"]["shot"], summary["longest"]["duration_s"]))
            print("holds        %s" % (", ".join(summary["holds"]) or "none"))
            print("under 0.6s   %s" % (", ".join(summary["fast_cuts"]) or "none"))
            print("must keep    %s" % (", ".join(summary["must_keep"]) or "none marked"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
