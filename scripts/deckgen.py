#!/usr/bin/env python3
"""Turn a shot list into a 16:9 storyboard deck you can present or print.

    python3 scripts/deckgen.py --plan examples/buno-shot-list.csv --out deck.html
    python3 scripts/deckgen.py --plan list.csv --title "BUNO / 24s" --out deck.html

The output is one self-contained HTML file: no server, no dependencies, opens on a
phone. Print it to PDF at 1920x1080 and every slide lands on one page. The palette
and layout follow docs/slide-deck-system.md.
"""

import argparse
import csv
import html
import sys

PAPER = "#F4EFEC"
INK = "#111827"
BLUE = "#345EB2"
HOT = "#E94E2A"
WARM = "#EC881B"
MUTED = "#9CA3AF"
LINE = "#E5E7EB"

CSS = """
@page { size: 1920px 1080px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; background: #d9d4d0; font-family: "Helvetica Neue", Arial, sans-serif; color: %(ink)s; }
.slide { width: 1920px; height: 1080px; background: %(paper)s; padding: 96px 120px;
         position: relative; page-break-after: always; overflow: hidden; }
.slide.title { background: %(blue)s; color: %(paper)s; display: flex; flex-direction: column; justify-content: center; }
.kicker { font-size: 26px; letter-spacing: 4px; text-transform: uppercase; color: %(warm)s; font-weight: 700; }
.slide.title .kicker { color: #ffd9a8; }
h1 { font-size: 108px; line-height: 1.05; margin: 28px 0 0; font-weight: 700; letter-spacing: -1px; }
.rule { width: 180px; height: 8px; background: %(hot)s; margin: 44px 0 36px; }
.meta { font-size: 34px; color: #dfe6f7; }
.num { font-size: 132px; font-weight: 700; line-height: 1; }
.dur { font-size: 40px; color: %(hot)s; font-weight: 700; }
.body { display: flex; gap: 80px; margin-top: 40px; }
.left { flex: 1; }
.right { width: 720px; }
.frame { width: 720px; height: 405px; border: 4px dashed %(line)s; border-radius: 6px;
         display: flex; align-items: center; justify-content: center; color: %(muted)s; font-size: 26px; }
.row { margin-top: 28px; }
.label { font-size: 22px; letter-spacing: 2px; text-transform: uppercase; color: %(muted)s; }
.value { font-size: 34px; margin-top: 6px; line-height: 1.35; }
.ar { direction: rtl; unicode-bidi: isolate; font-weight: 700; }
.footer { position: absolute; bottom: 56px; left: 120px; right: 120px; display: flex;
          justify-content: space-between; font-size: 22px; color: %(muted)s; border-top: 2px solid %(line)s; padding-top: 18px; }
.strip { display: flex; align-items: flex-end; gap: 10px; height: 260px; margin-top: 40px; }
.bar { background: %(ink)s; border-radius: 3px; }
.bar.hold { background: %(hot)s; }
.legend { font-size: 26px; color: %(muted)s; margin-top: 24px; }
@media print { body { background: #fff; } .slide { page-break-after: always; } }
""" % dict(paper=PAPER, ink=INK, blue=BLUE, hot=HOT, warm=WARM, muted=MUTED, line=LINE)


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [r for r in csv.DictReader(handle) if (r.get("shot") or "").strip()]


def esc(value):
    return html.escape((value or "").strip())


def shot_slide(row, index, total):
    shot = esc(row["shot"])
    duration = float(row["duration_s"])
    parts = ['<section class="slide">']
    parts.append('<div class="kicker"><span class="ar">لقطة</span> %s</div>' % shot.zfill(2))
    parts.append('<div class="num">%s<span class="dur"> &nbsp;%.2fs</span></div>' % (shot.zfill(2), duration))
    parts.append('<div class="body"><div class="left">')
    for label, key in (("Subject and action", "subject_action"),
                       ("Camera", "camera_angle"),
                       ("Height", "camera_height"),
                       ("Lens", "lens"),
                       ("Light", "lighting"),
                       ("Movement", "movement"),
                       ("Acceptance", "acceptance")):
        value = esc(row.get(key))
        if value:
            parts.append('<div class="row"><div class="label">%s</div><div class="value">%s</div></div>'
                         % (label, value))
    parts.append('</div><div class="right"><div class="frame">approved still goes here</div></div></div>')
    parts.append('<div class="footer"><span>%s</span><span>%d / %d</span></div>' % (esc(row.get("must_keep")) and
                 ("must keep: " + esc(row.get("must_keep"))) or "replaceable", index, total))
    parts.append("</section>")
    return "".join(parts)


def main(argv):
    parser = argparse.ArgumentParser(description="Build a storyboard deck from a shot list.")
    parser.add_argument("--plan", required=True)
    parser.add_argument("--title", default="Shot list")
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    rows = load(args.plan)
    if not rows:
        print("no shots in %s" % args.plan)
        return 1

    runtime = sum(float(r["duration_s"]) for r in rows)
    longest = max(float(r["duration_s"]) for r in rows)

    slides = []
    slides.append(
        '<section class="slide title"><div class="kicker">storyboard</div>'
        "<h1>%s</h1><div class=\"rule\"></div>"
        '<div class="meta">%d shots &nbsp;·&nbsp; %.2fs &nbsp;·&nbsp; average cut %.2fs</div>'
        '<div class="meta">%s</div></section>'
        % (esc(args.title), len(rows), runtime, runtime / len(rows), esc(args.subtitle))
    )
    for index, row in enumerate(rows, start=1):
        slides.append(shot_slide(row, index, len(rows)))

    bars = []
    for row in rows:
        duration = float(row["duration_s"])
        height = max(8, int(240 * duration / longest))
        bars.append('<div class="bar%s" style="height:%dpx;width:%dpx" title="shot %s, %.2fs"></div>'
                    % (" hold" if duration >= 1.5 else "", height, max(10, int(46 * duration / 0.5)),
                       esc(row["shot"]), duration))
    slides.append(
        '<section class="slide"><div class="kicker">the rhythm</div>'
        "<h1>%d shots, %.2fs</h1><div class=\"rule\"></div>"
        '<div class="strip">%s</div>'
        '<div class="legend">Each bar is one shot, its width is its duration. Orange bars are the holds of 1.5s or more.</div>'
        "</section>" % (len(rows), runtime, "".join(bars))
    )

    document = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
                "<title>%s</title><style>%s</style></head><body>%s</body></html>"
                % (esc(args.title), CSS, "".join(slides)))
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(document)
    print("wrote %s (%d slides)" % (args.out, len(slides)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
