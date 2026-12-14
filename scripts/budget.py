#!/usr/bin/env python3
"""Estimate how much work a shot list means before you start rendering.

    python3 scripts/budget.py --plan examples/buno-shot-list.csv
    python3 scripts/budget.py --plan examples/buno-shot-list.csv --rerolls 3 --render-minutes 8

Everything is arithmetic on numbers you pass in. No rates, prices or timings are
assumed: --render-minutes is how long one clip takes on your tool, and --rerolls
is how many extra attempts you allow per shot.
"""

import argparse
import csv
import sys


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if (r.get("shot") or "").strip()]
    shots = []
    for row in rows:
        try:
            shots.append((row["shot"].strip(), float(row["duration_s"])))
        except (KeyError, ValueError):
            raise SystemExit("row is not usable: %r" % (row,))
    return shots


def main(argv):
    parser = argparse.ArgumentParser(description="Estimate the work behind a shot list.")
    parser.add_argument("--plan", required=True)
    parser.add_argument("--rerolls", type=int, default=2, help="extra attempts allowed per shot (default 2)")
    parser.add_argument("--render-minutes", type=float, default=5.0,
                        help="minutes one clip takes to render (default 5, your number not mine)")
    parser.add_argument("--min-clip", type=float, default=1.5,
                        help="shortest clip your generator will produce (default 1.5s)")
    args = parser.parse_args(argv)

    shots = load(args.plan)
    runtime = sum(d for _, d in shots)
    count = len(shots)
    best = count
    worst = count * (1 + max(0, args.rerolls))
    short_slots = [s for s, d in shots if d < args.min_clip]
    holds = [s for s, d in shots if d >= 1.5]

    print("shots              %d" % count)
    print("runtime            %.2fs" % runtime)
    print("clips, best case   %d" % best)
    print("clips, worst case  %d  (%d rerolls per shot)" % (worst, args.rerolls))
    print("render time        %.0f to %.0f minutes at %.1f min a clip"
          % (best * args.render_minutes, worst * args.render_minutes, args.render_minutes))
    print("slots under %.1fs   %d  (%s)" % (args.min_clip, len(short_slots), ", ".join(short_slots) or "none"))
    print("holds (1.5s or more) %d  (%s)" % (len(holds), ", ".join(holds) or "none"))
    print("")
    print("Read it like this: the slots under %.1fs cannot be generated as shots, only trimmed" % args.min_clip)
    print("from a longer render, and every hold is a shot you cannot shorten without losing the beat.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
