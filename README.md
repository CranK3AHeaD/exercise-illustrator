# Exercise Illustrator

An agent skill for Claude that draws exercise illustrations in one consistent style. Each picture shows the full range of motion as numbered phases, with the target muscle in orange.

![Bodyweight squat in two phases](docs/bodyweight-squat.webp)
![Kneeling hip flexor stretch in two phases](docs/kneeling-hip-flexor-stretch.webp)
![Supine knee rolls in three phases](docs/supine-knee-rolls.webp)

It was built while illustrating more than 200 calisthenics and stretching exercises. The skill contains the lessons from that work: how to describe a pose, what to check, and how to fix mistakes without paying for a new drawing.

## Install

As a plugin in Claude Code:

```
/plugin install exercise-illustrator --marketplace CranK3AHeaD/exercise-illustrator
```

In the Claude app, choose *Add marketplace* and enter `CranK3AHeaD/exercise-illustrator`.

With the `skills` installer:

```bash
npx skills add CranK3AHeaD/exercise-illustrator
pip install numpy "pillow>=10.1"
```

Or by hand:

```bash
git clone https://github.com/CranK3AHeaD/exercise-illustrator
pip install -r exercise-illustrator/requirements.txt
mkdir -p ~/.claude/skills
cp -r exercise-illustrator/skills/exercise-illustrator ~/.claude/skills/
```

Drawing needs a Gemini API key in the environment. Never commit it.

```bash
export GEMINI_API_KEY=...
```

Then ask Claude Code, for example: *"Draw pictures for these five stretches."*

## Use the script on its own

```bash
cd exercise-illustrator/skills/exercise-illustrator
python3 scripts/illustrate.py draw sheet.png "2 figures side by side, exact side view facing right: BODYWEIGHT SQUAT. FIGURE 1: standing tall. FIGURE 2: thighs parallel to the floor, heels down. Orange: ONLY the front of the thighs."
python3 scripts/illustrate.py finish sheet.png squat.webp 2
```

| Command | What it does | Cost |
|---|---|---|
| `draw` | draws a sheet from a prompt and the style reference | paid |
| `edit` | makes one change to an existing picture | paid |
| `clean` | removes orange inside a box | free |
| `finish` | cuts out the phases, numbers them, saves WebP | free |

The paid commands use `gemini-3-pro-image`, about 0.13 US dollars per 2K sheet in December 2026. Set `GEMINI_IMAGE_MODEL` to use another model.

## Your own style

Replace `assets/style-reference.png` with a picture in your style and adapt `STYLE` in `scripts/illustrate.py`. Use a reference without highlighted muscles, otherwise the colour leaks into the new pictures.

## Limits

The pictures are AI-generated and need a human check. Some poses fail repeatedly, for example hands resting on their backs. They are no substitute for advice from a physiotherapist.

## License

[MIT](LICENSE)
