# Changelog

## Unreleased

- `promptgen.py`: still and video prompts straight from a shot list row.
- `deckgen.py`: a 16:9 storyboard deck as one self-contained HTML file, print-ready at 1920x1080.
- `brandcheck.py`: samples a clip, averages a region, and reports how far the brand colour moved.
- `budget.py`: clips, render minutes and the slots a generator cannot produce at the planned length.

- `clip_check.py --durations`: audit an edit from a CSV of durations measured earlier, without the renders on disk.
- `examples/buno-shot-list.csv`: the full 24-shot plan of a real 24s film, durations measured from the reference.
- `examples/buno-clip-durations.csv` and `examples/buno-audit.md`: a real audit, and the five shots that came up short.
- Eighteen more tests for the new tools (44 total).

## 0.1.0 - 2026-12-14

First version worth tagging.

- README rewritten around the seven-stage pipeline, with the status and the limitations stated.
- Docs: pipeline, reference analysis, brand lock, generator notes, deck system, clip acceptance.
- Templates: project brief, shot brief, shot list CSV.
- Prompts: prompt rules, still-frame pattern, video-shot pattern.
- Scripts: `shotlist.py` (validate and summarise a shot list), `clip_check.py` (clip durations against the plan), `reference_breakdown.py` (measure a reference film).
- Example: a shortened 24s coffee film brief and its shot list.
- MIT license.
