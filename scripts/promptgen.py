#!/usr/bin/env python3
"""Turn shot list rows into a still prompt and a video prompt.

    python3 scripts/promptgen.py --plan examples/buno-shot-list.csv --shot 4
    python3 scripts/promptgen.py --plan examples/buno-shot-list.csv --all
    python3 scripts/promptgen.py --plan examples/buno-shot-list.csv --all --out prompts/generated

The prompts follow prompts/still-frame-prompt.md and prompts/video-shot-prompt.md:
the camera and the action, one action per clip, the brand element pinned, and the
negative list kept short. Empty columns fall back to a stated default rather than
inventing a look.
"""

import argparse
import csv
import os
import sys

BRAND = "the brand element stays exactly as in the approved frame: shape, print, position"
NEGATIVE = "extra fingers, invented text, morphing, camera cut, change of subject"
VIDEO_HEADROOM = 0.3


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [r for r in csv.DictReader(handle) if (r.get("shot") or "").strip()]


PREPOSITIONS = ("at ", "above", "below", "from ", "on ", "in ", "inside", "under", "behind", "over ")


def height_phrase(value):
    """Keep a height that already carries its preposition; add "at" when it does not."""
    return value if value.lower().startswith(PREPOSITIONS) else "at " + value


def field(row, key, default):
    value = (row.get(key) or "").strip()
    return value or default


def still_prompt(row):
    action = field(row, "subject_action", "the subject, holding still")
    angle = field(row, "camera_angle", "eye level, front")
    height = field(row, "camera_height", "natural height")
    lens = field(row, "lens", "tight framing, background soft")
    light = field(row, "lighting", "one warm source from the side")
    return (
        "%s, %s, %s, %s, %s, the room still visible at the edges, "
        "photographic, no text added, 16:9."
        % (angle, action, height_phrase(height), lens, light)
    )


def video_prompt(row):
    action = field(row, "subject_action", "the subject, holding still")
    action = action[0].upper() + action[1:]
    movement = field(row, "movement", "camera locked off")
    try:
        slot = float(row["duration_s"])
    except (KeyError, ValueError):
        raise SystemExit("row for shot %s has no usable duration_s" % row.get("shot"))
    return (
        "Animate this frame. %s. Movement: %s. Light: unchanged from the still. %s. "
        "Duration: %.1fs (slot %.2fs, trim the rest). No cuts. No new subjects.\n"
        "Negative: %s." % (action, movement, BRAND, slot + VIDEO_HEADROOM, slot, NEGATIVE)
    )


def render(row):
    shot = row["shot"].strip()
    return (
        "## Shot %s (%.2fs)\n\n"
        "**Still**\n\n```\n%s\n```\n\n"
        "**Video**\n\n```\n%s\n```\n"
        % (shot, float(row["duration_s"]), still_prompt(row), video_prompt(row))
    )


def main(argv):
    parser = argparse.ArgumentParser(description="Generate prompts from a shot list.")
    parser.add_argument("--plan", required=True, help="shot list CSV")
    parser.add_argument("--shot", help="one shot number")
    parser.add_argument("--all", action="store_true", help="every shot")
    parser.add_argument("--out", help="folder to write one markdown file per shot")
    args = parser.parse_args(argv)

    rows = load(args.plan)
    if args.shot:
        chosen = [r for r in rows if r["shot"].strip() == args.shot.strip()]
        if not chosen:
            print("shot %s is not in %s" % (args.shot, args.plan))
            return 1
    elif args.all:
        chosen = rows
    else:
        parser.error("pass --shot N or --all")

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        for row in chosen:
            path = os.path.join(args.out, "shot%s.md" % row["shot"].strip().zfill(2))
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(render(row))
            print("wrote %s" % path)
        return 0

    for index, row in enumerate(chosen):
        if index:
            print("")
        print(render(row).rstrip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
