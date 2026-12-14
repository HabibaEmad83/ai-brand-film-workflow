# AI Brand Film Workflow

A method and a small toolkit for making short AI-generated brand films (15 to 40 seconds) that hold together as a film instead of a pile of nice clips.

The premise: a brand film is a briefing and editing problem long before it is a generation problem. Generators hand you five-second clips. They do not hand you a rhythm, a shot list, or packaging that stays the same from shot to shot. This repo is the scaffolding I reuse on every job: how to measure a reference film, how to turn it into a shot list, the brief I write per shot, the prompts that survive contact with a generator, the checks a clip has to pass, and a few scripts that keep the numbers honest.

Maintained by [Habiba Emad](https://github.com/HabibaEmad83).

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
| [`examples/buno-shot-brief.md`](examples/buno-shot-brief.md) | A real brief, shortened: a 24s coffee film |

## Quick start

No dependencies beyond Python 3. The two media scripts call `ffprobe` and `ffmpeg`.

```bash
# check a shot list and read its rhythm
python3 scripts/shotlist.py stats examples/shot-list-example.csv

# after rendering: does every clip fit its slot?
python3 scripts/clip_check.py --plan examples/shot-list-example.csv --clips ./clips

# measure a reference film: fps, frames, cuts, cut lengths
python3 scripts/reference_breakdown.py reference.mp4
```

`shotlist.py` exits non-zero when the list is not usable: missing columns, a duplicate shot number, a duration that is not a number, an empty acceptance check, a must-keep flag that is not yes/no.

## Status

Version 0.1.0, December 2026. In use on live client work. The method is stable enough that I follow it every time; the scripts are young and only handle what I have needed so far. There is no package and no release binary, on purpose: it is templates and small scripts you can read in one sitting.

Honest limitations, listed rather than hidden:

- `clip_check.py` compares durations only. It cannot tell you the clip is the wrong shot.
- `reference_breakdown.py` uses scene detection, which misses cuts inside a continuous movement and splits fast cuts unevenly. Treat its cut list as a first pass and correct it by eye.
- Nothing here automates generation. The generator APIs I use are either unavailable or change too often to wrap.

Open work is tracked in the issues.

## Where it has been used

- **BŪNÓ Specialty Coffee**, a 24s roastery film. The reference it was built against: 709 frames, 30 fps, 24 shots in 23.60s, average cut 0.98s.
- **CRIME Burgers**, a packaging brand-lock set (21 finals, overview, case study, four extensions) and a heist-themed film cut built on it.
- **VYRA**, an ad film plus the site it points at.
- **Tawseel**, a delivery ad.
- A **WhatsApp ad**, second cut, from the same pipeline.

## What this repository does not contain

Client assets, brand files, footage, final renders, and the prompts written for a specific client's product. The examples here are shortened and rewritten to show the shape of the work, not to hand over anyone's campaign.

## License

MIT, see [LICENSE](LICENSE).
