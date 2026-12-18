# color-match-menswear

![Hermes presenting shirts in a cyberpunk store](assets/hero.jpg)

Hey. If you can name maybe six colors and you've ever stood in a store going "uhhh, the grey
one?" this is for you. Point it at your closet (or your camera) and it tells you what a color
is *actually* called, what it goes with, and whether a jacket + shirt + pants combo works —
as a card you can actually look at.

![Color-match demo: name your color, get the hex swatch, get the verdict](assets/demo.gif)

- **You know grey, it's called stone.** Transforms everyday color words into the names on
  real retail tags, with an exact hex swatch so nobody has to imagine mustard.
- **Does this jacket go with this shirt?** One verdict: YES / NO / FIX, plus what to swap in
  when the answer is bad news.
- **Photograph the actual garment.** It measures the dominant color and names it.

## How it works

A 74-color dictionary (11 families) built around one idea: you don't need color theory, you
need the word that's on the tag and a yes/no. Every color carries its hex, a plain-English
"looks like", what it pairs with, what to avoid, and the search terms it's sold under.

Combos are judged by a short rule set — neutral + color, warm vs cool, denim as its own
neutral, one loud color at a time — and a NO/FIX answer always comes with a concrete
alternative. The rules are built into the script (`swatch.py check`), so the same outfit
gets the same verdict every time.

Photo mode matches colors by perceptual distance (CIELAB), not raw RGB, and says how sure
it is; when it isn't sure, the agent checks with Hermes's vision tool instead of guessing.

Cards are rendered from the true hex with Pillow. No image-generation AI guessing colors.

## Install

This is a multi-file skill (the dictionary and renderer are the product), so install the
whole thing, not a single file.

Option A — clone (simplest):

```bash
git clone https://github.com/rrtramel/color-match-menswear \
  ~/.hermes/skills/creative/color-match-menswear
```

Option B — Hermes CLI (multi-file aware):

```bash
hermes skills install https://raw.githubusercontent.com/rrtramel/color-match-menswear/main/SKILL.md
```

Then start a new session (or /reset) and try something like: "Match this grey jacket."

Note: on current Hermes, `hermes skills tap add` plus install-by-name does not resolve a
skill that lives at the repo root — use clone or the direct URL above instead.

Requires Pillow (`pip install pillow`, or `uv pip install --python "$(command -v python3)" pillow`
if your Python has no pip) wherever Hermes's `terminal` runs — on Docker, Modal
or Daytona backends that's the sandbox, not your machine. Cards use DejaVu, Liberation, Free
Sans or Arial if one is installed; otherwise Pillow's built-in font (Pillow 10.1+). Set
`SWATCH_FONT` / `SWATCH_FONT_BOLD` to a `.ttf` path to pick your own.

Cards show up as images in chat: on Telegram, Discord and the other gateways the agent puts
the file path in its reply; in Hermes Desktop it uses a media link.

## Tests

```bash
pip install pillow pytest
python3 -m pytest tests -q
```

## Honest limitations

- 74 curated colors, not the whole universe of fabric names, and dye lots mean real garments
  sit near a swatch, not exactly on one.
- The photo mode names the dominant color of the frame; photograph a garment, not a busy
  scene.
- The verdicts are friendly heuristics. If you actually know what you're doing, break them.

## Contributing

PRs welcome. If you know real retail color names better than I do, make the dictionary
better.

## Related

Another odd one, same author: [op1-field-skill](https://github.com/rrtramel/op1-field-skill) — a pocket assistant for the OP-1 Field.

## License

MIT
