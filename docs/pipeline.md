# The pipeline, stage by stage

Seven stages. Each one has a gate: something true that has to be true before the next stage starts. Skipping a gate is what turns a film into a folder of clips.

## 1. Constraints

Before a single frame, write down what the film has to survive:

- **Runtime.** 15s, 24s, 30s, 40s. A 24s film is roughly 20 to 26 shots. A 15s film is 12 to 16.
- **Aspect and placement.** 16:9 for a site or a presentation, 9:16 for a feed, both for a campaign. 9:16 is not a crop of 16:9: the framing has to be planned for it, and a wide roastery shot dies in a vertical crop.
- **Sound.** Most feed placements play silent first. Cut a version that works with no sound, then add audio.
- **Brand assets that must appear.** Packaging, logo, product, a specific colour. If the packaging has to be legible, that constrains the shot size: a logo across a crumpled sack is not readable at a wide angle.
- **Generator limits.** Resolution, maximum clip length, whether the tool accepts a reference image at all, and how long an exported file stays reachable. Write the numbers down; they decide the shot list, not the other way round.

**Gate:** a one-page brief exists and the generator limits are known numbers. See [`templates/project-brief.md`](../templates/project-brief.md).

## 2. Measure the reference

The reference film is the brief. Not a mood board, an actual film with an actual rhythm, broken into actual shots.

Count it: fps, frame count, duration, then every cut and its length. [`reference_breakdown.py`](../scripts/reference_breakdown.py) gives a first pass with scene detection; correct it by eye, because scene detection merges a fast pan and splits a slow dissolve.

What the numbers buy you: the distribution of cut lengths. A film that opens on four half-second shots and then holds 2.4s on one action is telling you where it wants to breathe. You cannot guess that from watching it twice.

Details and a worked example: [`reference-analysis.md`](reference-analysis.md).

**Gate:** a cut list with a duration per shot that adds up to the runtime, plus a note on which shots are the holds.

## 3. The shot list

One row per shot, in CSV, so a script can check it:

```
shot,duration_s,subject_action,camera_angle,camera_height,lens,lighting,movement,must_keep,acceptance
```

Rules I hold to:

- **One action per shot.** Two actions in one clip is how you get a clip that does neither.
- **A camera angle and a height for every shot.** "Close up" is not an angle. "Low, 30cm off the counter, looking up at the portafilter" is.
- **Mark the must-keep shots.** Usually three to five. They are the story. Everything else can be replaced by a similar shot; the must-keeps cannot.
- **Write the acceptance check before generating.** If you cannot say what makes the shot usable, you will accept anything.

`scripts/shotlist.py` validates the file and prints the rhythm: total, mean, shortest, longest, and how many cuts fall under 0.6s.

**Gate:** `shotlist.py` exits clean, and the total matches the runtime target.

## 4. Stills pass

Generate one still per shot before any video. This is the stage that saves the most money and the most time.

- Generate stills with the brand asset already in frame and the look already right: light direction, background, grade.
- Approve them as a set, not one by one. A still that looks great alone and wrong next to its neighbours is wrong.
- Fix the crop here. A wide frame that "will be fine in the edit" is not fine: it kills the light at the edges and turns a warm room into a black studio.
- Keep the approved still as the reference for the video step, so the clip inherits the world.

**Gate:** every must-keep shot has an approved still, and the stills read as one film when you flip through them.

## 5. Video pass

Animate the approved stills. One action per clip, camera move described explicitly, duration matched to the slot.

- Ask for the shot length you need, in seconds, and accept a clip slightly longer than the slot. Shorter than the slot is a redo.
- Budget re-rolls per shot (I allow two) and stop. The fifth re-roll of a bad brief is still a bad brief.
- Do not accept a clip that changes the subject to get the action right. Wrong person, wrong hands, wrong product: reject.
- Never accept one long take where the reference cuts. That single habit is what makes AI films feel slow.

**Gate:** every clip exists, and none is shorter than its slot.

## 6. Brand lock

Re-check every accepted clip for packaging, logo and product. Generators drift: a sack changes folds, a label loses a letter, a burger gains a layer.

The test is per clip, at full size, paused on the frames where the brand element is most visible. If it drifts, either re-roll or reframe so the element is out of focus rather than wrong.

More in [`brand-lock.md`](brand-lock.md).

**Gate:** a signed-off frame per shot where the brand element is visible.

## 7. Edit and deliver

- Cut to the reference rhythm first, with no music, and watch it. If the film does not work silent, audio will not save it.
- Check every clip's duration against the plan: `scripts/clip_check.py`.
- Watch the whole film once at normal speed without pausing. That is the only pass that matters, and it is the one everyone skips.
- Deliver a silent master and an audio master, and name them so nobody has to guess which is which.

**Gate:** the film watched start to finish, once, without a note.

## What goes wrong, in order of how often

1. **Too wide.** The crop is the whole film. Tight, with the world still visible at the edges.
2. **Killing the light.** Correcting a bad wide shot by darkening everything into studio black. It reads cheap, and the reference had daylight in it.
3. **Wrong action.** The clip is beautiful and doing the wrong thing: a spout macro where the reference had a kettle being lifted.
4. **One long take where the reference cuts.** Kills the rhythm.
5. **Planning around a tool's limits after the shot list is written.** Check resolution and clip length first.
6. **Trusting an export link.** Public links from generators expire. Download to local storage the day you approve the clip.
