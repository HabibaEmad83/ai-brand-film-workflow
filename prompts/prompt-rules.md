# Prompt rules

The prompt that works describes what the camera does. The prompt that fails describes how the film should feel.

## Rules

1. **One action per prompt.** If the sentence has "and then", split it.
2. **Name the angle and the height.** "Low, looking up at the spout from 20cm below it" beats "dynamic angle".
3. **Name the light's direction.** "Warm daylight from the left, window behind the subject" is a look. "Cinematic lighting" is a wish.
4. **Say what stays still.** Movement is the thing generators invent; stillness is the thing you have to ask for.
5. **Keep the subject identical across shots.** Reuse the approved still as the reference image, and describe the same person, wardrobe and object in the same words every time.
6. **Name the brand element explicitly** and ask for it to stay unchanged: print, shape, position.
7. **Do not stack adjectives.** Each one you add is a thing the model can drop. Five precise words beat twenty approximate ones.
8. **Put the negative list last and short.** Extra fingers, invented text, morphing, a second subject, a camera cut.
9. **Ask for the duration you need, plus a beat.** Never ask for exactly the slot; accept slightly long and trim.
10. **Write the acceptance check next to the prompt.** If you cannot say what makes the output usable, the prompt is not finished.

## Pattern

```
[shot type] of [one subject] [one action], [angle] at [height],
[lens look], [light direction and quality], [background],
[what stays still], [brand element and how it must stay], [duration].
Negative: [short list].
```

## What to do when it fails

- Wrong subject: the reference image is doing more work than the words. Change the reference, not the adjectives.
- Right subject, wrong action: shorten the sentence to the action alone.
- Right everything, wrong light: stop describing light and start describing the room.
- Morphing or invented text: the shot is too close to the brand element. Pull back, or drop the element from that shot.
