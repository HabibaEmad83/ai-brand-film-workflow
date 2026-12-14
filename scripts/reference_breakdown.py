#!/usr/bin/env python3
"""Measure a reference film: stream info, cut list and rhythm.

Usage:
    python3 scripts/reference_breakdown.py reference.mp4
    python3 scripts/reference_breakdown.py reference.mp4 --threshold 0.2
    python3 scripts/reference_breakdown.py reference.mp4 --fps 30

Scene detection is a first pass. It misses cuts inside a continuous movement and
splits fast pans, so step through the film and correct the list by eye.

Exit code is 0 on success, 2 when ffprobe or ffmpeg is missing.
"""

import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys

PTS = re.compile(r"pts_time:([0-9.]+)")


def stream_info(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate,nb_frames,duration,width,height",
         "-of", "json", path],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "ffprobe failed")
    stream = json.loads(result.stdout)["streams"][0]
    rate = stream.get("r_frame_rate", "0/1")
    num, _, den = rate.partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    return {
        "width": stream.get("width"),
        "height": stream.get("height"),
        "fps": round(fps, 3),
        "frames": int(stream["nb_frames"]) if str(stream.get("nb_frames", "")).isdigit() else None,
        "duration": float(stream.get("duration", 0) or 0),
    }


def cut_times(path, threshold):
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path,
         "-vf", "select='gt(scene,%s)',showinfo" % threshold,
         "-an", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    return [float(t) for t in PTS.findall(result.stderr)]


def main(argv):
    parser = argparse.ArgumentParser(description="Measure a reference film and list its cuts.")
    parser.add_argument("path", help="reference video file")
    parser.add_argument("--threshold", type=float, default=0.3,
                        help="scene change threshold, 0.2 to 0.5 (default 0.3)")
    parser.add_argument("--fps", type=float, default=None,
                        help="override the frame rate when the container lies")
    args = parser.parse_args(argv)

    for tool in ("ffprobe", "ffmpeg"):
        if shutil.which(tool) is None:
            print("%s not found. Install ffmpeg to measure a reference." % tool)
            return 2

    info = stream_info(args.path)
    fps = args.fps or info["fps"]
    duration = info["duration"]

    print("file        %s" % args.path)
    print("size        %sx%s" % (info["width"], info["height"]))
    print("fps         %s" % fps)
    print("frames      %s" % (info["frames"] if info["frames"] is not None else "unknown"))
    print("duration    %.2fs" % duration)
    print("")

    times = cut_times(args.path, args.threshold)
    bounds = [0.0] + [t for t in times if 0.0 < t < duration] + [duration]
    shots = []
    for start, end in zip(bounds, bounds[1:]):
        length = round(end - start, 2)
        if length > 0.02:
            shots.append(length)

    if not times:
        print("no cuts found at threshold %s." % args.threshold)
        print("Either the film is a single take, or the threshold is too high: try 0.2.")
        print("")

    print("cuts        %d (shot count %d)" % (len(times), len(shots)))
    print("average     %.2fs" % statistics.mean(shots))
    print("median      %.2fs" % statistics.median(shots))
    print("shortest    %.2fs" % min(shots))
    print("longest     %.2fs" % max(shots))
    print("")
    print("%-6s %8s %8s" % ("shot", "start", "length"))
    for index, (start, length) in enumerate(zip(bounds, shots), start=1):
        print("%-6d %8.2f %8.2f" % (index, start, length))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
