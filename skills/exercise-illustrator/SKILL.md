---
name: exercise-illustrator
description: Draws exercise illustrations in one consistent style, with the full range of motion as numbered phases. Use when someone needs pictures for strength, calisthenics, stretching or rehab exercises, for one exercise or a whole library.
---

# Exercise illustrator

Every picture shows the full range of motion of one exercise as 1 to 4 numbered phases, always in the same style: hand-inked physiotherapy drawing, white skin, blank face, teal shorts, white background, one orange patch on the target muscle.

## Files

- `scripts/illustrate.py`: draws a sheet, edits it, removes wrong colour, cuts and numbers the phases. Needs Python 3 with `numpy` and `pillow`.
- `assets/style-reference.png`: sent with every drawing. It has no orange on purpose, because colour in the reference leaks onto wrong muscles.
- `references/prompts.md`: prompts that worked. Read it before writing the first prompt.

Drawing calls the paid Gemini API with the key in `GEMINI_API_KEY`. Never ask for the key in chat, print it or commit it.

## Workflow

1. **Take stock.** List the exercises that still need a picture. State the number and the estimated cost, and get approval before a large paid run.
2. **Understand the movement.** Read the description, watch the video, then search the web. If the starting position or direction is still unclear, ask for a video. Do not guess: a text about pelvis, ribcage and head "moving like cogs" fits sitting, standing and lying down.
3. **Write the prompt in English.** Common exercise name, camera view, then each phase with joint angles, contact points and equipment. Rule out look-alikes (`NOT a bridge, buttocks stay on the floor`). End with `Orange: ONLY <muscle, side, which leg>`.
4. **Draw.**
   ```bash
   python3 scripts/illustrate.py draw sheet.png "2 figures side by side, exact side view: ..."
   ```
   To save money, put two exercises as two rows on one sheet with `--aspect 3:2`. Give difficult ones their own sheet. Run at most 6 calls at once, 10 led to HTTP 429.
5. **Look at every figure.** Right exercise? Two arms, two legs? Contact with floor and equipment? Correct side? Do the phases differ? Orange only on the target muscle? No text?
6. **Fix it, cheapest way first.**
   - Orange in the wrong place: `clean`, free. Only on skin, because it leaves a white spot on the shorts.
   - Phases nearly identical: show a single figure. Wrong side: mirror it.
   - One pose wrong: crop the good figure and ask `edit` for exactly one change.
   - Pose misunderstood again and again: render a simple 3D mannequin in that pose and have it traced.
   - Stop after two paid attempts and report the picture as weak.
7. **Finish.**
   ```bash
   python3 scripts/illustrate.py finish sheet.png squat.webp 2
   python3 scripts/illustrate.py finish sheet.png lunge.webp 2 --row bottom   # second row of a double sheet
   ```
   Check the cut whenever it prints a WARNING.
8. **Show the result.** Contact sheets with names, the weak pictures by name, and the approximate cost.

## Putting pictures into an app

Only after explicit approval. Save the old image paths first so the change can be undone, replace nothing but the image, and afterwards compare the number of pictures in the app with the number of files.

## Known limits

- The model does not draw hands resting on their backs.
- Subtle movements such as pelvic tilts tend to come out exaggerated. Ask for the small change explicitly.
- The pictures are checked by eye only. They do not replace advice from a physiotherapist.

## Cost

About 0.13 US dollars per 2K sheet in December 2026. Check the current price before large runs. Including corrections, expect about 0.15 dollars per exercise and up to 0.30 for difficult poses.
