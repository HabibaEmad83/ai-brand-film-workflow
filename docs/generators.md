# Generator and editor notes

My own observations on my own accounts, December 2026. Tools change fast: treat this as a starting point to verify, not as a spec.

## What I need from a generator

1. **Resolution.** 1080p minimum for a feed film, more for a site hero.
2. **Clip length.** Long enough to cover the longest hold in the shot list, with a little spare.
3. **Reference images.** Can it take an approved still and keep the subject, the light and the packaging?
4. **Repeatability.** Can I get the same subject twice, from two angles, and have it read as the same subject?
5. **A file I can keep.** If the export lives behind a link that expires, that is a risk to plan around.

## Notes

**Video generation.** The tool I use most renders 1080p and holds brand references (packaging, logo) well enough that the shot list survives contact with it. It has weekly usage limits on the free tier, which is a planning constraint: a 24-shot film is not a one-evening job on a free plan. Exported public links expire after about 48 hours, so approved clips get downloaded the day they are approved.

**Stills.** Image models are better than video models at brand assets, and cheaper to iterate. That is the whole reason for the stills-first pass: fix the frame while it is a still, then animate the frame you approved.

**A tool I dropped.** One flow-based video tool capped at 720p with 8-second clips, and its reference-image upload failed on the file I needed. 720p is below what a brand film needs, so it went. Check resolution and reference support before planning, not after.

**Editing.** A consumer editor is enough for a 24s cut if the timeline handles exact durations. What matters is that cuts land on the planned frames, not the software's brand.

**Measurement.** `ffprobe` and `ffmpeg` are the only tools here I would call non-negotiable. Every number in this repo came out of them.

## What I do not do

- I do not plan a film around a tool I have not tested with the brand's actual packaging.
- I do not trust a generated clip's duration; I measure it.
- I do not keep a film's only copy behind someone else's expiring link.
