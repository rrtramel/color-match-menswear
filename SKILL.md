---
name: color-match-menswear
description: Name garment colors and judge outfit color combos.
version: 1.3.0
author: rrtramel (github.com/rrtramel)
license: MIT
metadata:
  hermes:
    category: creative
    tags: [fashion, color, menswear, styling, wardrobe]
---
# Menswear Color Match Skill

Turns everyday color words ("the grey one", "dark yellow") into the retail name on the tag,
with an exact hex swatch, and gives a YES / NO / FIX verdict on jacket + shirt + pants
combos with a concrete swap. It does not teach color theory or keep a wardrobe database.

## When to Use
- "What color even IS this?" — they know it's grey, the tag says something else.
- "Does this jacket go with this shirt?" — they want a verdict, not a lecture.
- "What pants work with a mustard shirt?" — they want a name they can say in a store.
- They send a photo of a garment and ask what color it is or what goes with it.

## Prerequisites
- Python 3 with **Pillow** in the environment where `terminal` runs. Check once per
  session with `python3 -c "import PIL"`; if it fails, run `pip install pillow` via
  `terminal`. On Docker / Modal / Daytona backends this is the sandbox, not the host.
- A TrueType font is used if one is found (DejaVu, Liberation, FreeSans, Arial). If the
  script warns that none was found, cards still render with Pillow's built-in font
  (Pillow ≥ 10.1); set `SWATCH_FONT` / `SWATCH_FONT_BOLD` to a `.ttf` path to override.
- `vision_analyze` for photo mode when the measurement is not confident.

## How to Run
All rendering goes through `terminal` with the bundled script. Use the substituted path
`${HERMES_SKILL_DIR}`; if it appears literally (template vars disabled), use the path from
the `[Skill directory: …]` line instead. Never run `scripts/swatch.py` relative to the
current directory — the agent's working directory is not the skill folder.

```bash
python3 ${HERMES_SKILL_DIR}/scripts/swatch.py single "Mustard" -o swatches/mustard.png
python3 ${HERMES_SKILL_DIR}/scripts/swatch.py combo -t "Dressed-down office" \
  -v "NO - mustard vs royal is two loud colors" -s "white or powder blue shirt" \
  "Mustard shirt" "Royal blue suit" -o swatches/combo.png
python3 ${HERMES_SKILL_DIR}/scripts/swatch.py photo /abs/path/to/their_photo.jpg -o swatches/theirs.png
python3 ${HERMES_SKILL_DIR}/scripts/swatch.py list [FAMILY]
```

- Garment specs are "Retail name + garment word" ("Olive Grey jacket", "Cream oxford").
  The garment word picks the JACKET / SHIRT / PANTS label and any garment-specific shade.
  `"Name#RRGGBB"` overrides the color with an exact hex.
- The script prints the **absolute path** of each PNG it writes. Give every distinct `-o`
  path when rendering several cards.
- **Delivering cards:** put each printed absolute path on its own line in your reply, bare
  (not in backticks or a code block). The Hermes gateway detects the path and attaches the
  image natively (Telegram photo, Discord attachment). Also give the hex in text as fallback.

## Quick Reference

### Files
- `references/colors.md` — the dictionary (read with `read_file` when you need a color's
  facts): everyday→retail map, 74 colors × hex / looks-like / pairs-with / avoid-with /
  sold-as, per-garment shade modifiers, worked examples, palette provenance. Hexes are
  measured from real fabric swatches, not web-palette values.
- `scripts/swatch.py` — Pillow renderer: `single`, `combo` (2–4 garments), `photo`, `list`.

### Neutrals
- **Universal neutrals** — work with warm AND cool: navy, charcoal, graphite, heather grey,
  white, off-white, black, denim (indigo or light-wash jeans).
- **Warm neutrals** — olive, tan, khaki, camel, cream, ivory, ecru, espresso, taupe.
- **Bridges** — stone, sage, greige sit between warm and cool.

### Verdict rules (apply in order; the first that fires decides)
1. **Avoid list wins.** If any piece's dictionary "Avoid with" names another piece's color
   → NO (FIX if swapping one piece solves it).
2. **Two loud colors** (mustard + royal, terracotta + emerald) → NO, unless a neutral piece
   separates them → FIX: swap one loud piece to a neutral or add a neutral third piece.
3. **Warmth clash.** Compare only pieces that are NOT universal neutrals or bridges. Cool
   (steel, powder, sky, slate, cornflower, cobalt, lavender) against warm (warm neutrals,
   mustard, rust, burgundy, burnt orange, terracotta) → NO. Swap the odd piece for its
   warm/cool twin or a bridge.
4. **Head-to-toe same family** (olive + khaki, navy + midnight) with no contrast piece →
   FIX: add white, cream or a heather break.
5. **Neutral + color.** At least one neutral and at most one loud color → YES. Navy
   carries mustard; navy + grey carries burgundy.
6. **When in doubt:** the operative neutral — navy + their color + white/cream.

Also: **patterns ≤ 1** (presume solids unless told otherwise). **Leather:** brown with warm
or lighter outfits; black with black, navy, dark grey; cordovan bridges both.

### Verdict template (MANDATORY)
- Exactly **YES / NO / FIX**, then ≤ 2 lines of why.
- **NO or FIX MUST end with "Swap to: X, Y or Z"** — concrete retail names. Pass it to the
  card with `-s`; the script warns if a NO/FIX card has no swap. Safe swaps when stuck:
  white, cream, heather grey, washed denim.
- **YES:** name the anchor ("navy carries it") and tie up any loose end.

## Procedure
1. **Parse** the garments from the message ("grey jacket, dark yellow shirt").
2. **Translate** each color word with the everyday→retail map. For an ambiguous word
   ("dark yellow", "reddish") give the 1–2 closest retail names, not a menu of ten.
3. **Photo mode** (they sent a garment photo instead of a color): run `photo` on the local
   path of their image, then read the DOMINANT and CONFIDENCE lines:
   - **HIGH** → use the measured color as-is.
   - **MEDIUM** → confirm with `vision_analyze` before naming; keep the measured hex only
     if vision agrees.
   - **LOW** → MANDATORY: name the color from `vision_analyze`. The frame is mixed or the
     garment isn't the largest region. Take the hex from the matching palette line if
     there is one; if the garment region is unclear, ask which part to measure.
4. **Options mode** — the DEFAULT whenever fewer than all three slots (jacket, shirt,
   pants) are given. Fill each missing slot with 3–4 candidates, never one answer:
   - **Safe** (at least one): a neutral matched to the anchors' warmth. Shirts: off-white,
     cream, powder blue, heather grey. Pants: navy, charcoal, tan, olive. Jackets over a
     shirt + pants: navy, charcoal, tan, camel.
   - **Echo**: picks up a secondary hue already in an anchor (a tweed's blue overcheck →
     powder blue; tan threads → cream or camel).
   - **Pop**: max one per menu, labelled "this one's a statement"; skip it if the anchors
     are already loud.
   - Candidates are solids, obey the rules above, and never hit an anchor's avoid list.
5. **Combo check** (all three given, or they ask for a verdict): apply the rules, write the
   verdict per the template.
6. **Render** with `terminal` (see How to Run): `single` for a color question; one
   `combo` card per option titled `Option 1: Cream oxford`; one `combo` card for a verdict.
7. **Reply**, in this order: retail name + sold-as aliases + hex; one line works-with, one
   line avoid-with; the verdict + Swap to (if a combo); the options menu (one line each:
   retail name, hex, why, when — "office", "evening", "casual"; at most 4 lines); then the
   card paths, one per line. Photo answers say the color was measured from their photo.
8. If they named all three pieces, offer at most two swap alternatives per piece, and only
   render cards for the swaps they ask to see.

### Owned colors (this conversation only)
If they say what they own ("I own white and powder blue oxfords, an olive field jacket"),
mark matching candidates **OWN** and rank them ahead of equal-tier **BUY** options; tag
card titles `(OWN)` / `(BUY)`. Ownership never overrides the rules. Do **not** write the
owned list to memory unless they ask you to remember their wardrobe — it is meant to be
re-stated per conversation.

## Pitfalls
- Running the script by a relative path from the wrong directory → "No such file". Always
  use `${HERMES_SKILL_DIR}/scripts/swatch.py`.
- Reusing one `-o` path for several option cards overwrites them; give each its own.
- Unknown color errors mean the spec has no retail name in it ("pink shirt"). Translate
  first ("Blush shirt"), or use `Name#RRGGBB`.
- Remote terminal backends: the user's photo and the skill folder must be visible inside
  the sandbox. If `photo` can't open the file, fall back to `vision_analyze` alone and say
  the color wasn't measured.
- Photo mode measures the whole frame. A garment on a bed or a hanger against a wall works;
  a busy scene returns LOW — that is the signal to use vision, not an error.
- Dye lots and lighting move real garments off a swatch; say "closest to" when dE > 10.
- Don't free-style color theory. One verdict, ≤ 2 lines why, one swap line.

## Verification
- `python3 ${HERMES_SKILL_DIR}/scripts/swatch.py list` prints 11 families.
- A rendered card path exists and was included bare in the reply.
- Every NO / FIX verdict in the reply has a "Swap to:" line with retail names.
- Every open slot got 3–4 candidates with at least one Safe option.
