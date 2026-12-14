# Still-frame prompt

Stills are where the film is decided. They are cheap, they are fast to iterate, and they carry the brand asset better than any video model.

## Order of work

1. Generate the frame with the brand asset in place and the look final: light direction, background, grade.
2. Put it next to the brand's own photography. If it reads as a different brand, stop.
3. Approve as a set: flip through all the stills in shot order. A still that is good alone and wrong next to its neighbours is wrong.
4. Keep the approved still. It is the reference image for the video pass.

## Template

```
[shot type] of [subject with the brand object], [one action or pose],
[angle] at [height], [lens look], [light direction and quality],
[background and how much of it survives], [colour note matching brand values],
photographic, no text added, 16:9.
```

## Notes

- **Keep the world at the edges.** A frame corrected into black studio background loses the room the film lives in. The tight crop is right; the darkness is not.
- **One light source.** Two sources is how a still starts looking like a render.
- **Do not let the model write.** Any label text comes from the real artwork, never from the model's imagination.
- **Ask for the frame, not the film.** Motion in a still prompt produces motion blur and a compromised composition.
