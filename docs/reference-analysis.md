# Measuring a reference film

The reference is the brief. Watching it three times gives you an impression; counting it gives you a shot list.

## What to measure

| Number | Why it matters |
| --- | --- |
| Duration | Sets the shot budget. About one shot per second at a fast rhythm. |
| Frame rate | 24, 25, 30 or 60. A 30 fps reference cut at 0.5s is 15 frames; you cannot fudge that in a 24 fps timeline. |
| Frame count | Confirms duration and frame rate agree. |
| Shot count | The number you are actually matching. |
| Cut lengths, in order | The rhythm. This is the part people skip and the part that decides whether the film feels alive. |
| The holds | Where the film stops cutting and lets one action play. Usually two or three, and usually the ones you remember. |

## How to get the numbers

Stream info:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=r_frame_rate,nb_frames,duration,width,height \
  -of default=noprint_wrappers=1 reference.mp4
```

Cut list, first pass, with scene detection:

```bash
ffmpeg -i reference.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2
```

`scripts/reference_breakdown.py` runs both and prints the shot durations plus the rhythm summary.

Scene detection is a first pass, not the answer:

- It **misses** a cut inside a continuous movement, or between two shots of the same subject in the same light.
- It **splits** a fast whip pan into two shots.
- It is **sensitive** to the threshold: 0.3 is a reasonable start, 0.2 finds more, 0.5 finds only hard cuts.

So: run it, then step through the film and correct the list. Ten minutes of stepping beats a wrong shot count.

## Worked example: a 24s coffee film

A roastery brand film I built against a reference:

- 709 frames, 30 fps, **23.60s**, **24 shots**, average cut **0.98s**.
- Opening: four shots around **0.5s** each. Hands on a sack, the sack opening from the top, a scoop going into a hopper, beans hitting the drum. Fast, close, one action per shot.
- Then the film slows for a logo and a cup section, around **1.2 to 1.6s** per shot.
- Middle: fast again, mostly under a second.
- A **2.40s** hold on a sample scoop, which is the shot the film wants you to remember.
- A **2.43s** near-static pour-over to end on.

Two things that only the numbers showed:

1. **The sequence is not a process.** It does not run bean to cup in order. It jumps: roast, then bar, then roast again. That is what stops it reading like an explainer film, and it is invisible if you only watch it.
2. **The holds are not at the end.** The longest shots are in the middle and at the very end; the opening is the fastest part. A film that opens slow and ends fast feels backwards, and that is exactly what a first cut tends to do.

## Turning the numbers into a shot list

- Copy the cut lengths first, then adjust for what your generator can actually do.
- If the reference has four 0.5s shots and your generator renders 5s minimum, do not plan four 5s shots. Plan one shot that reads in 0.5s and cut into it, or re-think the opening.
- Mark the holds as must-keep. Everything around them is replaceable.
- Keep the total within a second of the target. A 24s film that lands at 27s is a different film.
