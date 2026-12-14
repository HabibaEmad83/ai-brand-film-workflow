#!/usr/bin/env python3
"""Check whether a brand colour survives the grade in a set of clips.

    python3 scripts/brandcheck.py --clips ./clips --hex 6B1F33
    python3 scripts/brandcheck.py --clips ./clips --hex 6B1F33 --region 0.35,0.35,0.30,0.30
    python3 scripts/brandcheck.py --clips ./clips --hex 6B1F33 --tolerance 10

It samples one frame per clip, averages the pixels inside the region you name, and
compares that average with the brand's own hex value. A clip that drifts past the
tolerance is a grade or a generator problem, not a taste question.

Region is fractions of the frame: x,y,width,height. The default is the middle third.
Exit code is 0 when every clip holds, 1 when one drifts, 2 when ffmpeg is missing.
"""

import argparse
import os
import shutil
import subprocess
import sys

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"}
MAX_DISTANCE = 441.6729559300637  # sqrt(3 * 255^2)


def hex_to_rgb(value):
    raw = value.strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) != 6:
        raise SystemExit("not a hex colour: %r" % value)
    return tuple(int(raw[i:i + 2], 16) for i in (0, 2, 4))


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height:format=duration", "-of", "json", path],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "ffprobe failed")
    import json
    payload = json.loads(result.stdout)
    stream = payload["streams"][0]
    duration = float(payload.get("format", {}).get("duration", 0) or 0)
    return int(stream["width"]), int(stream["height"]), duration


def mean_colour(path, at, region):
    width, height, _ = probe(path)
    rx, ry, rw, rh = region
    crop = "crop=%d:%d:%d:%d" % (
        max(2, int(width * rw)), max(2, int(height * rh)),
        max(0, int(width * rx)), max(0, int(height * ry)),
    )
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", "%.3f" % at, "-i", path, "-vf", crop,
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True,
    )
    data = result.stdout
    if not data:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip() or "no frame")
    pixels = len(data) // 3
    return tuple(sum(data[i::3]) / pixels for i in range(3))


def main(argv):
    parser = argparse.ArgumentParser(description="Check a brand colour across clips.")
    parser.add_argument("--clips", required=True, help="folder of clips")
    parser.add_argument("--hex", required=True, help="brand colour, e.g. 6B1F33")
    parser.add_argument("--region", default="0.333,0.333,0.334,0.334",
                        help="x,y,width,height as fractions of the frame")
    parser.add_argument("--at", type=float, default=None,
                        help="seconds into the clip to sample (default: the middle)")
    parser.add_argument("--tolerance", type=float, default=12.0,
                        help="allowed distance in percent of the RGB range (default 12)")
    args = parser.parse_args(argv)

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("ffmpeg and ffprobe are needed for this check.")
        return 2

    try:
        region = tuple(float(part) for part in args.region.split(","))
    except ValueError:
        raise SystemExit("--region wants four numbers: x,y,width,height")
    if len(region) != 4:
        raise SystemExit("--region wants four numbers: x,y,width,height")

    brand = hex_to_rgb(args.hex)
    files = sorted(
        os.path.join(args.clips, name) for name in os.listdir(args.clips)
        if os.path.splitext(name)[1].lower() in VIDEO_EXT
    )
    if not files:
        print("no clips found in %s" % args.clips)
        return 1

    print("brand      #%02X%02X%02X" % brand)
    print("region     %s" % (args.region,))
    print("tolerance  %.1f%%" % args.tolerance)
    print("")
    print("%-34s %-14s %-14s %8s  %s" % ("clip", "brand", "measured", "distance", "status"))

    failures = 0
    for path in files:
        _, _, duration = probe(path)
        at = args.at if args.at is not None else max(0.0, duration / 2)
        try:
            measured = mean_colour(path, at, region)
        except RuntimeError as error:
            print("%-34s %-14s %-14s %8s  unreadable (%s)"
                  % (os.path.basename(path)[:34], "-", "-", "-", error))
            failures += 1
            continue
        distance = sum((a - b) ** 2 for a, b in zip(measured, brand)) ** 0.5
        percent = distance / MAX_DISTANCE * 100
        status = "ok" if percent <= args.tolerance else "DRIFT"
        if status == "DRIFT":
            failures += 1
        print("%-34s %-14s %-14s %7.1f%%  %s"
              % (os.path.basename(path)[:34],
                 "#%02X%02X%02X" % brand,
                 "#%02X%02X%02X" % tuple(int(round(c)) for c in measured),
                 percent, status))

    print("")
    print("%d of %d clips hold the brand colour" % (len(files) - failures, len(files)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
