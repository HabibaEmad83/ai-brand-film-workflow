# Audit: a real 24s coffee film, checked with the three scripts

This is the first time these scripts were pointed at a finished job instead of a sample. The job: a 24s brand film for a specialty coffee roaster, built shot by shot against a reference film the client supplied.

Everything below came out of the scripts. Nothing was estimated by hand.

![The audit table](buno-audit.png)

## Where the numbers come from

- **The plan** (`buno-shot-list.csv`): 24 shots, durations measured frame by frame from the reference film: 709 frames at 30 fps, 23.60s, 24 shots. The durations are the reference's own cut lengths, not rounded guesses.
- **The clips** (`buno-clip-durations.csv`): durations read with `ffprobe` from the rendered clips on the day they were delivered, 1920x1080 at 30 fps. Eighteen of the 24 were recorded. Shots 19 to 24 were never measured, so they show as `no measurement` rather than being filled in.
- **Framing and acceptance checks**: read from the reference analysis, one line per shot. The lens column is left empty where the reference never recorded one.

## What `shotlist.py` said

```
shots        24
total        23.59s
mean cut     0.98s
median cut   0.90s
shortest     shot 10 at 0.43s
longest      shot 24 at 2.43s
holds        14, 24
under 0.6s   1, 2, 3, 5, 10, 11, 12, 17
must keep    4, 6, 14, 18, 24
```

The plan holds together: 24 shots summing to 23.59s against a 23.60s target, with eight cuts under 0.6s. Eight sub-half-second cuts is a fast film, and it is the number that explains why a single long take never works in this slot.

## What `clip_check.py` said

```
$ python3 scripts/clip_check.py --plan examples/buno-shot-list.csv \
    --durations examples/buno-clip-durations.csv
```

13 of 24 shots fit. Twelve are longer than their slot, which is fine: you trim into the cut. Five are **shorter than their slot**, which is not fine: a clip that runs out before the cut lands either shortens the shot or leaves a hole.

| Shot | Planned | Clip | Delta | Why it matters |
| --- | --- | --- | --- | --- |
| 6 | 0.90s | 0.60s | -0.30 | the logo shot: the name has less time over the steam |
| 7 | 1.13s | 0.50s | -0.63 | the milk pour, the longest miss in the first half |
| 13 | 1.47s | 1.00s | -0.47 | the slow push on the round window, the film's first breath |
| 14 | 2.40s | 1.50s | -0.90 | **the longest hold in the film**: the sample scoop |
| 18 | 1.17s | 0.90s | -0.27 | the only full face in the film |

The single most useful line is shot 14. The reference holds 2.40s on the sample scoop, and the clip is 1.50s, so the film's one deliberate pause cannot be held at the planned length. That is a re-render, not an edit decision.

Shot 1 is the other number worth reading: planned 0.53s, clip 2.30s. That is deliberate, not an error: the approved opening is a longer beat than the reference's first shot, so the film starts a little slower than the reference does. Worth knowing before someone compares the two side by side.

## What `reference_breakdown.py` would add

It measures a reference film directly: fps, frames, cut list, cut lengths. The reference file for this job is not in this repository (client material), so the run is not reproduced here. The numbers it produces are already in the plan above, measured the same way on the same file.

## What I changed in the workflow because of this

1. **Measure the clip the day it is delivered, not at the edit.** Five short clips sat unnoticed until an audit, and the one that mattered was the film's biggest hold.
2. **Re-render against the slot, not against the look.** A clip that looks right and runs 0.9s short of the hold is a redo.
3. **Add `--durations`.** The renders were no longer on disk when the audit ran, so `clip_check.py` can now read a CSV of durations measured earlier and audit an edit after the fact.
4. **Plan sub-second shots around what the generator will actually give you.** Eight of the 24 shots are under 0.6s. A tool that renders a 1.5s minimum makes those shots trims, not generations.
