---
name: color-match-menswear
description: Name garment colors and judge outfit color combos.
version: 1.4.1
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
  session with `python3 -c "import PIL"`. If it fails, install it via `terminal` with the
  first that works: `python3 -m pip install pillow`, then
  `uv pip install --python "$(command -v python3)" pillow` (for a Python without pip).
  On Docker / Modal / Daytona backends this is the sandbox, not the host.
- A TrueType font is used if one is found (DejaVu, Liberation, FreeSans, Arial). If the
  script warns that none was found, cards still render with Pillow's built-in font
  (Pillow ≥ 10.1); set `SWATCH_FONT` / `SWATCH_FONT_BOLD` to a `.ttf` path to override.
- `vision_analyze` for photo mode when the measurement is not confident.

## How to Run
All commands go through `terminal` with the bundled script. **First get the skill folder's
absolute path**, in this order:
1. This path, if Hermes filled it in: `${HERMES_SKILL_DIR}` (it should read as an absolute
   path; if it still shows a dollar sign and braces, it wasn't filled in — skip it).
2. `skill_dir` in the skill-loading tool result, or the `[Skill directory: …]` line.
3. Otherwise `search_files target='files'` for `swatch.py` under `~/.hermes/skills`.

Write that absolute path into every command. Never pass an unfilled `$HERMES_SKILL_DIR`
style variable to the shell: unset, it expands to nothing and the command becomes
`/scripts/swatch.py`. The agent's working directory is not the skill folder,
so a bare `scripts/swatch.py` fails too. Below, `SKILL` stands for that absolute path.

```bash
python3 SKILL/scripts/swatch.py check "Mustard shirt" "Royal blue suit"
python3 SKILL/scripts/swatch.py single "Mustard" -o swatches/mustard.png
python3 SKILL/scripts/swatch.py combo -t "Dressed-down office" \
  -v "NO - mustard vs royal is two loud colors" -s "white or powder blue shirt" \
  "Mustard shirt" "Royal blue suit" -o swatches/combo.png
python3 SKILL/scripts/swatch.py combo -v "FIX - head-to-toe green, no contrast" \
  -a "white tee or cream oxford" "Olive chinos" "Khaki shirt" -o swatches/fix.png
python3 SKILL/scripts/swatch.py photo /abs/path/to/their_photo.jpg -o swatches/theirs.png
python3 SKILL/scripts/swatch.py list [FAMILY]
```

- **Garment specs** are "Retail name + garment word" ("Olive Grey jacket", "Cream oxford").
  The garment word picks the JACKET / SHIRT / PANTS label and any garment-specific shade.
  `"Name#RRGGBB"` overrides the color with an exact hex.
- **`check`** prints one line per garment — label, name, **card hex**, role (universal /
  warm-neutral / bridge / loud or quiet color, warm or cool) — then
  `VERDICT: YES|NO|FIX (rule N: reason)`. Use that verdict. Override it only for something
  the script can't see (patterns, leather, formality, an avoid-with note with a condition
  like "unless styled") and say why in the reply.
- **`combo`** prints the same garment lines, then the PNG path. `single` and `photo` print
  the PNG path. Paths are absolute; give each card its own `-o`.
- **Which hex to quote:** the card hex from these lines (garment-adjusted, e.g. a navy
  jacket is #41506B, base navy #2C3243). Quote the base hex only for a `single` color answer.

### Delivering cards
Send each card as an image, using what the current surface renders:
- **Messaging gateway** (Telegram, Discord, Slack, WhatsApp…): the absolute path on its own
  line, bare — not in backticks or a code block. The gateway attaches it as an image.
- **Hermes Desktop / app chat:** `[Image: <file name>](#media:<absolute path, URL-encoded>)`,
  every `/` written as `%2F`, e.g.
  `[Image: option-1-navy.png](#media:%2Fhome%2Fyou%2Fswatches%2Foption-1-navy.png)`
- Use exactly one form per card, never both — a surface that understands both would attach
  the card twice. Your context says which platform you're on. Always give the hex in text.

## Quick Reference

### Files
- `references/colors.md` — the dictionary (read with `read_file` when you need a color's
  facts): everyday→retail map, 74 colors × hex / looks-like / pairs-with / avoid-with /
  sold-as, per-garment shade modifiers, worked examples, palette provenance. Hexes are
  measured from real fabric swatches, not web-palette values.
- `scripts/swatch.py` — rule checker and Pillow renderer: `check`, `single`, `combo`
  (2–4 garments), `photo`, `list`.

### Roles (what `check` prints)
- **Universal neutrals** — work with warm AND cool: navy, midnight, charcoal, graphite,
  gunmetal, heather grey, white, off-white, black, denim.
- **Warm neutrals** — olive, olive grey, tan, khaki, camel, cream, ivory, ecru, espresso, taupe.
- **Bridges** — stone, sage, greige: go with warm or cool.
- **Colors** — everything else. **Loud** = a saturated swatch (CIELAB chroma ≥ 35: the
  yellows, oranges, crimson, brick, rust, salmon, emerald, cobalt, amethyst) plus royal and
  turquoise. **Cool**: steel, powder, sky, slate, cornflower, cobalt, lavender. **Warm**: the
  orange, yellow and brown families plus burgundy, oxblood, wine, brick, maroon. Every other
  color goes with either warmth.

### Verdicts
- **NO** = two pieces clash. One piece has to be replaced.
- **FIX** = nothing clashes, but the outfit is missing a contrast. Adding a contrast piece,
  or swapping one piece for a lighter one, completes it.
- **YES** = no rule fires.

### Verdict rules (apply in order; the first that fires decides)
1. **Avoid list.** A piece's dictionary "Avoid with" names another piece's color → **NO**.
   (Avoid-with notes about head-to-toe looks are handled by rule 4.)
2. **Two loud colors with no neutral** anywhere in the outfit → **NO**. If a neutral piece
   (universal, warm neutral or bridge) is also worn, the rule does not fire — continue.
3. **Warmth clash.** A cool color worn with a warm color or warm neutral → **NO**.
   Universal neutrals, bridges and either-warmth colors never clash.
4. **Head-to-toe one family** (olive + khaki, navy + midnight) with no contrast piece
   (white, off-white, cream, ivory, ecru, heather grey) → **FIX**.
5. Otherwise → **YES**.

Also: **patterns ≤ 1** (presume solids unless told otherwise). **Leather:** brown with warm
or lighter outfits; black with black, navy, dark grey; cordovan bridges both. These two are
judged by you, not the script.

### Verdict template (MANDATORY)
- Exactly **YES / NO / FIX**, then ≤ 2 lines of why (the rule's reason in plain words).
- **NO MUST end with "Swap to: X, Y or Z"** — concrete retail names replacing the clashing
  piece. Card: `-s "..."`.
- **FIX MUST end with "Add: X or Y"** (the contrast piece to add) and/or **"Swap to: …"** (a
  lighter replacement). Card: `-a "..."` and/or `-s "..."`.
- The script warns if a NO card has no `-s`, or a FIX card has neither. Safe choices when
  stuck: white, cream, heather grey, washed denim — or navy + their color + white/cream.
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
   - Candidates are solids, and every candidate must get YES from `check` together with
     the anchors. Drop any that doesn't and pick another.
5. **Combo check** (all three given, or they ask for a verdict): run `check`, then write
   the verdict per the template.
6. **Render** with `terminal` (see How to Run): `single` for a color question; one
   `combo` card per option titled `Option 1: Cream oxford`; one `combo` card for a verdict.
7. **Reply** — keep it short; the cards carry the detail. Shape by question:
   - **"What color is this?"** — retail name, sold-as aliases, base hex; one line
     works-with, one line avoid-with; the card. Photo answers add that the color was
     measured from their photo.
   - **Verdict** — YES / NO / FIX, ≤ 2 lines why, then Swap to (NO) or
     Add / Swap to (FIX); the card.
   - **Options** — one line naming the anchors and their retail names; then the menu, one
     line per candidate: retail name, card hex, Safe / Echo / Pop, why, when ("office",
     "evening", "casual"). At most 4 lines. No works-with / avoid-with lines for
     candidates. Then the cards, one per option.
8. If they named all three pieces, offer at most two swap alternatives per piece, and only
   render cards for the swaps they ask to see.

### Owned colors (this conversation only)
If they say what they own ("I own white and powder blue oxfords, an olive field jacket"),
mark matching candidates **OWN** and rank them ahead of equal-tier **BUY** options; tag
card titles `(OWN)` / `(BUY)`. If they haven't said what they own, use no tags at all. Ownership never overrides the rules. Do **not** write the
owned list to memory unless they ask you to remember their wardrobe — it is meant to be
re-stated per conversation.

## Pitfalls
- `/scripts/swatch.py: No such file` means an unset skill-folder variable reached the
  shell. Resolve the skill folder first (How to Run) and type the absolute path.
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
- `python3 SKILL/scripts/swatch.py list` prints 11 families.
- Every verdict matches `check`, or the reply says why it was overridden.
- Every card was sent in the form this surface renders (bare path or media link).
- Every NO has a "Swap to:" line, and every FIX an "Add:" or "Swap to:" line, with retail
  names.
- Every open slot got 3–4 candidates with at least one Safe option.
