---
name: color-match-menswear
description: Color-match menswear when you only know basic color names.
version: 1.2.2
license: MIT
tags: [fashion, color, menswear, styling, wardrobe]
---
# Menswear Color Match

The skill that stops you standing in a store going "uh, the grey one." Built on a simple
truth: you don't need color theory, you need the name that's on the tag and a yes/no on
whether it goes together.

## When to use
- "What color even IS this?" — you know it's grey, but the tag says something else.
- "Does this jacket go with this shirt?" — you want a verdict, not a lecture.
- "What pants work with a mustard shirt?" — you want a name you can say out loud in a store.

## Core idea: translation, not education
Two moves, nothing more:
1. **Translate** everyday color words into the retail term + exact hex (`references/colors.md`).
2. **Verdict** on combos (rules below): YES / NO / FIX + one-line why + what-instead.

## Files
- `references/colors.md` — the dictionary: everyday→retail map, every color's hex, looks-like,
  pairs-with, avoid-with, sold-as (retail search aliases), per-garment shade modifiers, plus
  the combo rules, mandatory verdict template, and worked examples. Single source of truth.
  Palette v1.1: hexes are garment-grounded (measured brand fabric swatches), not web-palette
  values. Provenance and the old→new diff are documented at the bottom of the file.
- `scripts/swatch.py` — Pillow renderer: single-color card, combo sheet (2–4 garments), and
  PHOTO MODE that measures a real garment photo and maps it to the nearest named color.
  Needs Pillow (`python3 -c "import PIL"`; install with `pip install pillow` if absent).

## Workflow
1. **Parse garments** from the user line ("grey jacket, dark yellow shirt") into color words.
2. **Translate** each via the everyday→retail map. If the user's word is ambiguous ("dark
   yellow", "reddish"), give the 1–2 closest retail names, not a menu of ten.
3. **Photo mode** (user sends a photo of the actual garment instead of a color): run
   `python3 scripts/swatch.py photo <img> -o /abs/path/out.png`, read the palette printouts,
   the DOMINANT line, and the CONFIDENCE line, then apply the measure→confidence→defer
   protocol:
   - **CONFIDENCE: HIGH** → use the measured result as-is.
   - **CONFIDENCE: MEDIUM** → run vision analysis on the photo to confirm the color before
     naming it; reconcile to the measured hex only if vision agrees.
   - **CONFIDENCE: LOW** → MANDATORY defer to vision. The frame is mixed or the garment is
     not the largest region (cars, shelves, busy scenes). Name the color from the visual
     description, and reconcile the hex from the vision-identified garment region if it
     appears in the palette printout. If region is ambiguous, ask the user which part of
     the garment to measure.
4. **Options mode (DEFAULT whenever the user named fewer than all three slots).**
   If they ask "what shirt" and give a jacket, or give a jacket+shirt and want pants, or show
   one piece and want the rest: fill every missing slot with 3-4 options (see §Options mode),
   never one answer. Numbered card per option, one-line why each.
5. **Combo check** (all three slots present, or the user asks for a direct verdict): apply
   the rules §Rules, produce verdict + ≤2 lines of why + the MANDATORY swap (see §Verdict
   template). No color-theory essays.
6. **Render the card(s):**
   ```bash
   python3 scripts/swatch.py single "Mustard" -o /abs/path/mustard.png
   python3 scripts/swatch.py combo -t "Dressed-down office" -v "NO - mustard vs royal is two loud colors" \
     -s "swap the shirt to white or powder blue" "Mustard shirt" "Royal blue suit" -o /abs/path/combo.png
   python3 scripts/swatch.py photo /abs/path/jacket.jpg -o /abs/path/yourjacket.png
   ```
6. **Reply:** retail name (the searchable word), sold-as aliases, hex code, one line each of
   works-with / avoid-with, the verdict + swap if it was a combo, then send the rendered image.

## Rules (verdict logic)
1. **Neutral + color.** Navy, charcoal, heather grey, olive, tan/khaki, white, black, denim are
   neutrals. One neutral + one color always works. If ≥1 garment is neutral and ≤1 is loud
   saturation → YES.
2. **Warmth matching.** Cool (navy, grey, steel blue, white) plays with cool. Warm (olive, tan,
   camel, mustard, rust, burgundy, cream) plays with warm. Warmth mismatch is the #1
   "something's off" look → NO, what-instead: swap the odd piece for its warm/cool twin.
3. **Two loud colors** (mustard + royal blue, terracotta + emerald) → NO unless a neutral
   separates them. FIX: swap one to a neutral or add a neutral third piece.
4. **Denim is its own neutral** — indigo pairs with nearly everything warm; light denim with all.
5. **Head-to-toe same family** (olive+khaki, navy+black) needs a contrast piece (white / cream /
   heather break) → otherwise FIX.
6. **Patterns ≤ 1.** Presume solids unless the user says otherwise.
7. **Leather:** brown leather with warm / brown-lighter outfits; black leather with black, navy,
   dark grey. Cordovan bridges both.
8. **When in doubt:** answer with the operative neutral — navy + their color + white/cream.

## Verdict template (MANDATORY)
- **NO or FIX verdicts MUST end with a concrete "Swap to: X, Y or Z".** A "no" without an
  alternative leaves the user standing in the closet as stuck as before. The card renders a
  dedicated SWAP TO line via `-s "swap to ..."`; if the renderer warns that a NO/FIX verdict
  has no swap, go back and add one.
- **YES verdicts:** name the anchor ("navy carries it") and tie up any loose end (e.g. "add a
  white tee to separate them").
- The safe default swap when stuck: white, cream, heather grey, or washed denim.

## Options mode (the default answer for "what should I wear with X")
Whenever a slot is missing, hand over a MENU, not a single outfit. Max 4, min 3 candidates per
slot, and every candidate is typed so the user knows the risk level:

- **Safe** — a neutral that works with the given anchors no matter what. At least one of
  these per menu, chosen for the anchors' warmth:
  - Shirt options: off-white / cream / powder blue / heather grey.
  - Pants options: navy / charcoal / tan / olive.
  - Jacket options over a given shirt+pants: navy / charcoal / tan / camel.
- **Echo** — picks up a hue already in the anchors. Look at the pattern threads and the
  dictionary "looks like" line: a tweed with a blue overcheck echoes to powder blue; tan
  threads echo to cream or camel. Give an echo whenever an anchor has a recognizable
  secondary hue.
- **Pop** — one deliberate contrast, MAX one pop per menu, and label it as such
  ("this one's a statement"). Skip the pop entirely if the anchors are already loud.
- Rules: patterns stay ≤1 total (the user's patterned piece owns it; candidates are solid).
  Warmth: cold anchors get cool-leaning safes; warm anchors get warm-leaning safes. Never
  offer a candidate the dictionary flags "avoid" against an anchor's color.

**Output shape (hard):**
1. In chat first: the current fit's verdict if all three are present (YES/NO/FIX), then the
   menu as one line per candidate = retail name + hex + why + when ("office", "evening",
   "casual"). No more than 4 lines for the menu.
2. One numbered combo card per candidate — the user's fixed pieces PLUS the candidate —
   title like `Option 1: Cream oxford`. Render each with the combo subcommand. When the
   user has declared owned colors, tag the title like `Option 1: Cream oxford (OWN)` vs
   `(BUY)`.
3. If the user named all three already, still offer at most two swap alternatives per piece
   ("or swap the shirt to powder blue") with cards only for the swaps they ask to see.

## Owned-colors declaration (session-level)
The user can state which pieces they already own ("I own: white and powder blue oxfords,
pink chinos, an olive field jacket"). The agent holds that set for THIS conversation only
and applies it in Options mode:
- Candidates matching an owned color are marked **OWN** and ranked ahead of equal-tier buys.
- Candidates not owned are marked **BUY** so the user knows which option means opening the
  wallet.
- NOT persisted. Deliberate: this is a stateless, offline skill. No wardrobe database, no
  files, no sync. If a new session asks about options again, the set is re-stated by the
  user or simply not known. Document this in any writeup: the feature is an in-conversation
  memory aid, not an inventory system.
- Ownership never overrides the rules: an owned color that breaks warmth/neutral/pattern
  rules is skipped, not force-ranked.

## Worked example
User: "This grey jacket — is it grey or olive? What goes with it?"
- Resolve: grey with a green undertone = **Stone** (#9B948C, warm grey), or **Sage** if greener.
- Pairs with: cream, navy, olive, tan. Avoid: pastel pink (warm-vs-cool clash that reads muddy).
- Render `single "Stone"`, plus a combo card if they name actual garments.

## Output rules (hard)
- Always give the **retail search term** — that's the whole point ("say rust in the store, not
  dark orange-red") — plus its **sold-as aliases** from the dictionary (the card shows them).
- Always give the **hex** + **swatch card image**.
- Pairs / avoid: **one line each**. Verdicts: exactly **YES / NO / FIX**, ≤2 lines why,
  and for NO/FIX always the **Swap to:** line.
- Missing a slot? **Options mode: 3-4 candidates, one numbered card each** — never a single
  answer for an open slot.
- Sent swatches as images (PNG), hex in text as fallback. Photo-mode answers: name the color,
  then note it was measured from their photo.
