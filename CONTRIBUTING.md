# Contributing

This is a working repo, not a product. It exists because I use it on every film, and because the method is easier to argue about when it is written down.

## Useful contributions

- A failure mode I have not listed, with the shot that failed and what the generator did.
- A fix to a script: a shot list format the validator rejects wrongly, a clip naming pattern `clip_check.py` does not match, a scene-detection case `reference_breakdown.py` gets wrong.
- A translation of a template, if you work in a language other than English.

## Not useful

- Adding a dependency. The scripts use the Python standard library and `ffprobe`, and that is the point.
- Claims about a tool's quality without a file, a duration and a date. Notes in `docs/generators.md` are dated observations, so a correction needs the same.
- Anything that removes a gate. The two gates (a measured shot list, an acceptance check per clip) are the whole method.

## Ground rules

- No client assets, brand files, footage or renders in a pull request.
- One change per pull request, with the reason in the description.
- If you change a script, say which command you ran and what it printed.

## Issues

Bug reports and "this did not work on my footage" reports are the most useful thing you can send. Include the shot list row and the clip duration if you can.
