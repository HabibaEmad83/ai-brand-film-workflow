# Video-shot prompt

The clip is an animated version of an approved still. Not a new idea.

## Template

```
Animate this frame. [One action], [direction and speed], [what stays still].
Camera: [move or locked off], [angle] at [height].
Light: [unchanged from the still].
The [brand element] stays exactly as in the frame: shape, print, position.
Duration: [slot + 0.3s]. No cuts. No new subjects.
Negative: extra fingers, invented text, morphing, camera cut, change of wardrobe.
```

## Notes

- **Reference image first.** If the tool accepts an image, the image is the brief and the text is only the instruction.
- **One action, one direction.** "Turns the paddle once, clockwise, and stops" is a clip. "Stirs and looks up and smiles" is three clips the model will merge badly.
- **Locked off is a choice.** Half the shots in a fast film should have no camera move at all. Movement everywhere is what makes AI footage feel like a screensaver.
- **Never accept a long take where the reference cuts.** Ask for the shot you need and cut into it.
- **Measure the file.** Clip duration comes from `ffprobe`, not from the tool's label. Then `scripts/clip_check.py` against the shot list.
- **Download on approval.** Public export links expire; local copies do not.
