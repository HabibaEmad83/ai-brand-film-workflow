# AI Brand Film Workflow

[![CI](https://github.com/HabibaEmad83/ai-brand-film-workflow/actions/workflows/ci.yml/badge.svg)](https://github.com/HabibaEmad83/ai-brand-film-workflow/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/github/license/HabibaEmad83/ai-brand-film-workflow)](LICENSE)
[![Python 3.10 | 3.12](https://img.shields.io/badge/python-3.10%20%7C%203.12-345EB2)](.github/workflows/ci.yml)

A method and a small toolkit for making short AI-generated brand films (15 to 40 seconds) that hold together as a film instead of a pile of nice clips.

The premise: a brand film is a briefing and editing problem long before it is a generation problem. Generators hand you five-second clips. They do not hand you a rhythm, a shot list, or packaging that stays the same from shot to shot. This repo is the scaffolding I reuse on every job: how to measure a reference film, how to turn it into a shot list, the brief I write per shot, the prompts that survive contact with a generator, the checks a clip has to pass, and a few scripts that keep the numbers honest.

Maintained by [Habiba Emad](https://github.com/HabibaEmad83).

## Contents

- [Why this exists](#why-this-exists)
- [The pipeline in seven steps](#the-pipeline-in-seven-steps)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [What the scripts print](#what-the-scripts-print)
- [Tests and CI](#tests-and-ci)
- [Status](#status)
- [Where it has been used](#where-it-has-been-used)
- [What this repository does not contain](#what-this-repository-does-not-contain)
- [License](#license)

## Why this exists

The first cut of every AI brand film I made failed the same way. The clips looked good one at a time, and the film read as a slideshow: no rhythm, the same camera angle four times, and a coffee sack that changed shape between shots.

None of that was a model problem. It was a missing brief, and no reference film measured properly. So the workflow here is built around two gates:

1. **A measured shot list before any generation.** Duration, angle, height, lens look, light direction, movement, and an acceptance check, per shot, taken from a reference film I have counted frame by frame.
2. **An acceptance check before any clip reaches the edit.** If a clip needs the edit to hide something, it is a redo.

Everything else in this repo exists to make those two gates cheap to run.

## The pipeline in seven steps

1. **Constraints first.** Runtime target, aspect ratio, where it plays, whether it plays with sound, which brand assets must appear, and what the generator can actually do (resolution, clip length, whether it holds a reference image).
2. **Measure the reference.** Frames, fps, shot count, cut lengths, where the film slows down. See [`docs/reference-analysis.md`](docs/reference-analysis.md).
3. **Write the shot list.** One row per shot in a CSV that a script can check: [`templates/shot-list.csv`](templates/shot-list.csv), validated with `scripts/shotlist.py`.
4. **Stills pass.** One approved still per shot, brand elements already correct, look already correct. Nothing moves to video before this pass is signed off.
5. **Video pass.** Animate the approved stills, one action per clip, with a re-roll budget per shot.
6. **Brand lock.** Every clip re-checked for packaging, logo and product consistency: [`docs/brand-lock.md`](docs/brand-lock.md).
7. **Edit and deliver.** Cut to the reference rhythm, check every clip's duration against its slot, deliver a silent master plus the audio version.

The long version, with what goes wrong at each stage, is in [`docs/pipeline.md`](docs/pipeline.md).

## Repository layout

| Path | What it is |
| --- | --- |
| [`docs/pipeline.md`](docs/pipeline.md) | The seven stages in detail, with the failure modes I keep hitting |
| [`docs/reference-analysis.md`](docs/reference-analysis.md) | How to measure a reference film, and what the numbers tell you |
| [`docs/brand-lock.md`](docs/brand-lock.md) | Keeping packaging, logo and product identical across shots |
| [`docs/generators.md`](docs/generators.md) | Dated notes on the generators and editors I use, with their limits |
| [`docs/slide-deck-system.md`](docs/slide-deck-system.md) | The Arabic-first 16:9 deck system I use to present a film before making it |
| [`docs/clip-acceptance.md`](docs/clip-acceptance.md) | The per-clip checklist |
| [`templates/shot-brief-template.md`](templates/shot-brief-template.md) | The per-shot brief I fill in before generating |
| [`templates/project-brief.md`](templates/project-brief.md) | The one-page project brief that sits above the shot list |
| [`templates/shot-list.csv`](templates/shot-list.csv) | The shot list format the scripts read |
| [`prompts/prompt-rules.md`](prompts/prompt-rules.md) | Rules that keep prompts about the camera instead of the mood |
| [`prompts/still-frame-prompt.md`](prompts/still-frame-prompt.md) | Still-frame prompt pattern |
| [`prompts/video-shot-prompt.md`](prompts/video-shot-prompt.md) | Video-shot prompt pattern |
| [`scripts/shotlist.py`](scripts/shotlist.py) | Validate a shot list and print its rhythm |
| [`scripts/clip_check.py`](scripts/clip_check.py) | Compare clip durations against the planned slots |
| [`scripts/reference_breakdown.py`](scripts/reference_breakdown.py) | Measure a reference film and list its cuts |
| [`scripts/promptgen.py`](scripts/promptgen.py) | Turn a shot list row into a still prompt and a video prompt |
| [`scripts/deckgen.py`](scripts/deckgen.py) | Build a 16:9 storyboard deck as one self-contained HTML file |
| [`scripts/brandcheck.py`](scripts/brandcheck.py) | Check whether a brand colour survives the grade across clips |
| [`scripts/budget.py`](scripts/budget.py) | Estimate clips, render time and the slots your tool cannot generate |
| [`examples/buno-shot-brief.md`](examples/buno-shot-brief.md) | A real brief, shortened: a 24s coffee film |
| [`examples/buno-shot-list.csv`](examples/buno-shot-list.csv) | The full 24-shot plan, measured from the reference film |
| [`examples/buno-clip-durations.csv`](examples/buno-clip-durations.csv) | Clip durations read with `ffprobe` on the delivered renders |
| [`examples/buno-audit.md`](examples/buno-audit.md) | The three scripts pointed at a finished job, and what they caught |
| [`tests/`](tests/) | Unit tests for the three scripts, plus a fixture renderer |
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml) | CI: the tests and the three scripts, on every push |

## Quick start

No dependencies beyond Python 3. The two media scripts call `ffprobe` and `ffmpeg`.

```bash
# check a shot list and read its rhythm
python3 scripts/shotlist.py stats examples/shot-list-example.csv

# after rendering: does every clip fit its slot?
python3 scripts/clip_check.py --plan examples/shot-list-example.csv --clips ./clips

# measure a reference film: fps, frames, cuts, cut lengths
python3 scripts/reference_breakdown.py reference.mp4

# audit an edit whose renders are gone: durations measured earlier, in a CSV
python3 scripts/clip_check.py --plan examples/buno-shot-list.csv --durations examples/buno-clip-durations.csv

# prompts for one shot, ready to paste
python3 scripts/promptgen.py --plan examples/buno-shot-list.csv --shot 4

# a storyboard deck you can present on a phone or print to PDF
python3 scripts/deckgen.py --plan examples/buno-shot-list.csv --title "BUNO / 24s" --out deck.html

# did the grade move the brand colour?
python3 scripts/brandcheck.py --clips ./clips --hex 6B1F33

# how much work is behind this list?
python3 scripts/budget.py --plan examples/buno-shot-list.csv --rerolls 2 --render-minutes 6
```

`shotlist.py` exits non-zero when the list is not usable: missing columns, a duplicate shot number, a duration that is not a number, an empty acceptance check, a must-keep flag that is not yes/no.

## What the scripts print

Real output, from the example files in this repository.

```console
$ python3 scripts/shotlist.py stats examples/shot-list-example.csv
shot list is usable: examples/shot-list-example.csv

shots        8
total        9.80s
mean cut     1.23s
median cut   1.00s
shortest     shot 1 at 0.50s
longest      shot 4 at 2.40s
holds        4, 8
under 0.6s   1, 2
must keep    2, 4, 8
```

```console
$ python3 scripts/clip_check.py --plan examples/shot-list-example.csv --clips /tmp/clips
shot    planned   actual    delta  status
1          0.50     0.52    +0.02  ok
2          0.50     0.52    +0.02  ok
3          1.20     1.20    +0.00  ok
4          2.40     2.40    +0.00  ok
5          1.00     1.00    +0.00  ok
6          0.80     0.80    +0.00  ok
7          1.00     1.00    +0.00  ok
8          2.40     2.40    +0.00  ok

8 of 8 shots fit
```

Those clips are placeholders rendered by `tests/make_fixtures.py` at exactly the planned lengths, which is why the deltas are near zero. On a real render the deltas are the point: a `SHORT` row is a re-render, a `long` row is a trim in the edit.

```console
$ python3 scripts/reference_breakdown.py /tmp/reference.mp4
file        /tmp/reference.mp4
size        320x180
fps         25.0
frames      125
duration    5.00s

cuts        3 (shot count 4)
average     1.25s
median      1.20s
shortest    0.60s
longest     2.00s

shot      start   length
1          0.00     1.00
2          1.00     1.40
3          2.40     0.60
4          3.00     2.00
```

Four solid colours, so the cuts are exact. On a real reference the same command finds the cuts it can and misses the ones it cannot; correct the list by eye, as [`docs/reference-analysis.md`](docs/reference-analysis.md) says.

## Tests and CI

```bash
python3 -m unittest discover -s tests -v
```

44 tests across the seven scripts: valid input that has to pass, and broken input that has to fail (a missing column, a duplicate shot number, a duration that is not a number, an empty acceptance check, a clip shorter than its slot, a missing `ffprobe`, a threshold that finds no cuts). The media tests render their own fixtures with `ffmpeg` and skip cleanly when it is not installed.

CI runs the tests and the three media scripts on Python 3.10 and 3.12 on every push and pull request: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## In the browser

There is a single-page version of the checker: **[shotlist-studio](https://github.com/HabibaEmad83/shotlist-studio)**, live at <https://habibaemad83.github.io/shotlist-studio/>. It runs offline, takes the same CSV, and gives you the same verdict, the rhythm and the prompts on a phone.

## Status

Version 0.1.0, December 2026. In use on live client work. The method is stable enough that I follow it every time; the scripts are young and only handle what I have needed so far. There is no package and no release binary, on purpose: it is templates and small scripts you can read in one sitting.

Honest limitations, listed rather than hidden:

- `clip_check.py` compares durations only. It cannot tell you the clip is the wrong shot.
- `reference_breakdown.py` uses scene detection, which misses cuts inside a continuous movement and splits fast cuts unevenly. Treat its cut list as a first pass and correct it by eye.
- Nothing here automates generation. The generator APIs I use are either unavailable or change too often to wrap.

Open work is tracked in the issues.

## Where it has been used

- **BŪNÓ Specialty Coffee**, a 24s roastery film. The reference it was built against: 709 frames, 30 fps, 24 shots in 23.60s, average cut 0.98s.
  Audited with these scripts after delivery: 13 of 24 shots fit their slot, five were short, and the worst of them was the film's longest hold (2.40s planned, 1.50s clip). See [`examples/buno-audit.md`](examples/buno-audit.md).
- **CRIME Burgers**, a packaging brand-lock set (21 finals, overview, case study, four extensions) and a heist-themed film cut built on it.
- **VYRA**, an ad film plus the site it points at.
- **Tawseel**, a delivery ad.
- A **WhatsApp ad**, second cut, from the same pipeline.

## What this repository does not contain

Client assets, brand files, footage, final renders, and the prompts written for a specific client's product. The examples here are shortened and rewritten to show the shape of the work, not to hand over anyone's campaign.

## License

MIT, see [LICENSE](LICENSE).
