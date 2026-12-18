#!/usr/bin/env python3
"""swatch.py - render menswear color swatch cards as PNGs.

Reads the color dictionary from ../references/colors.md (single source of truth).

Commands:
  single NAME [-o OUT]            one big swatch card with facts
  combo [OPTIONS] GARB [GARB..]   combo sheet (2-4 garments)
  check GARB GARB [GARB..]        rule-based YES/NO/FIX for 2-4 garments
  photo IMG [-o OUT]              measure a garment photo -> nearest named color + card
  list [FAMILY]                   list dictionary names

Garment spec: "Name" resolves through the dictionary (longest retail name in the spec wins,
then sold-as aliases); "Name#HEX" overrides the color.
Labels (JACKET / SHIRT / PANTS / ...) are auto-detected from the garment name.

Examples:
  python3 swatch.py single "Mustard" -o out/mustard.png
  python3 swatch.py combo -t "Office" -v "NO - too loud together" -s "white or light blue shirt" \
      "Mustard shirt" "Royal blue suit" -o out/combo.png
  python3 swatch.py photo jacket.jpg -o out/yourjacket.png

Prints the absolute path of every PNG it writes (one per line) so the agent can
hand it to the chat gateway. Fonts: set SWATCH_FONT / SWATCH_FONT_BOLD to override.
"""
import argparse
import math
import os
import re
import sys
import time
from collections import Counter

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
COLORS_MD = os.path.join(HERE, "..", "references", "colors.md")

# (regular, bold) font candidates, tried in order. Covers Debian/Ubuntu, Fedora/Arch,
# macOS and Windows, so cards stay readable outside a full Linux desktop install.
FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/freefont/FreeSans.ttf",
     "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf",
     "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
]

BG, TCOL, DIM = (28, 28, 32), (235, 235, 235), (168, 168, 175)
INK = (120, 200, 255)
GOOD, BAD, WARN = (120, 220, 150), (236, 108, 96), (242, 190, 92)

_FONT_CACHE = {}
_warned_font = False


def font(size, bold=False):
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    f = None
    env = os.environ.get("SWATCH_FONT_BOLD" if bold else "SWATCH_FONT")
    paths = ([env] if env else []) + [c[1] if bold else c[0] for c in FONT_CANDIDATES]
    for p in paths:
        if p and os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                break
            except OSError:
                continue
    if f is None:
        global _warned_font
        if not _warned_font:
            print("WARNING: no TrueType font found; using Pillow's built-in font. "
                  "Set SWATCH_FONT / SWATCH_FONT_BOLD to a .ttf path for best results.",
                  file=sys.stderr)
            _warned_font = True
        try:
            f = ImageFont.load_default(size=size)  # Pillow >= 10.1: scalable
        except TypeError:
            raise SystemExit("No TrueType font found and Pillow is older than 10.1. "
                             "Run `pip install -U pillow` or set SWATCH_FONT to a .ttf file.")
    _FONT_CACHE[key] = f
    return f


def load_colors():
    colors = {}
    if not os.path.exists(COLORS_MD):
        raise SystemExit(f"colors table not found: {COLORS_MD}")
    lines = open(COLORS_MD, encoding="utf-8").read().splitlines()
    # only the rows between '## Dictionary' and the next '## ' header count
    active = False
    for line in lines:
        if line.startswith("## "):
            active = line.strip() == "## Dictionary"
            continue
        if not active:
            continue
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 6 or cells[0].lower() == "name":
            continue
        name, family, hexv, looks, pairs, avoid = cells[:6]
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", hexv):
            continue
        sold = cells[6] if len(cells) >= 7 else ""
        colors[name.lower()] = dict(name=name, family=family, hex=hexv.upper(),
                                    looks=looks, pairs=pairs, avoid=avoid, sold_as=sold)
    return colors


def load_modifiers():
    """name(lower) -> {garment_class: hex}, from the '## Garment shade modifiers' section."""
    mods = {}
    lines = open(COLORS_MD, encoding="utf-8").read().splitlines()
    active = False
    for line in lines:
        if line.startswith("## "):
            active = line.strip() == "## Garment shade modifiers"
            continue
        if not active or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 7 or cells[0].lower() == "color":
            continue
        name, pants, shirt, knit, jacket, coat, tie = cells[:7]
        m = {}
        for cls, h in (("pants", pants), ("shirt", shirt), ("knit", knit),
                       ("jacket", jacket), ("coat", coat), ("tie", tie)):
            if re.fullmatch(r"#[0-9A-Fa-f]{6}", h):
                m[cls] = h.upper()
        if m:
            mods[name.lower()] = m
    return mods


GARMENT_CLASS = {
    "SHOES": None, "TIE": "tie", "SWEATER": "knit", "COAT": "coat", "JACKET": "jacket",
    "SHIRT": "shirt", "PANTS": "pants", "JEANS": "pants", "SUIT": "jacket",
    "CARDIGAN": "knit", "PIECE": None,
}


def shade_for(entry, label, mods):
    """Return the garment-context hex for an entry+label, falling back to the base hex."""
    cls = GARMENT_CLASS.get(label)
    if cls:
        m = mods.get(entry["name"].lower(), {}).get(cls)
        if m:
            return m, True
    return entry["hex"], False


def resolve(spec, colors):
    spec = spec.strip()
    m = re.search(r"#[0-9A-Fa-f]{6}", spec)
    if m:
        name = spec[: m.start()].strip() or "Custom"
        return dict(name=name, family="Custom", hex=m.group(0).upper(),
                    looks="Custom HEX color", pairs="See agent verdict",
                    avoid="See agent verdict", sold_as=name, spec=spec)
    key = spec.lower()

    def hit(entry):
        c = dict(entry)
        c["spec"] = spec
        return c

    if key in colors:
        return hit(colors[key])
    # 1. a dictionary name inside the spec ("Olive Grey jacket"). Longest name first,
    #    whole words only, so "Olive Grey" beats "Olive" and "Off-White" beats "White".
    for k in sorted(colors, key=len, reverse=True):
        if _contains_word(key, k):
            return hit(colors[k])
    # 2. a sold-as alias inside the spec ("bordeaux sweater" -> Burgundy).
    for alias, entry in _aliases(colors):
        if _contains_word(key, alias):
            return hit(entry)
    # 3. a partial name ("heather" -> Heather Grey).
    for k in sorted(colors, key=len):
        if len(key) >= 3 and key in k:
            return hit(colors[k])
    names = ", ".join(sorted(set(c["name"] for c in colors.values())))
    raise SystemExit(f"unknown color: {spec!r}. Use a retail name (see references/colors.md). "
                     f"Known: {names}")


def _contains_word(text, phrase):
    return re.search(rf"(?<![a-z]){re.escape(phrase)}(?![a-z])", text) is not None


def _aliases(colors):
    """(alias, entry) pairs from the Sold-as column, longest alias first.
    Dictionary order breaks ties, so the first color to list an alias owns it."""
    out = []
    for entry in colors.values():
        for part in re.split(r"[,/]", entry.get("sold_as", "")):
            a = re.sub(r"\(.*?\)", "", part).strip().lower()
            if len(a) >= 3:
                out.append((a, entry))
    return sorted(out, key=lambda p: -len(p[0]))


def hex_to_rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def garment_label(name):
    n = name.lower()
    for kw, lab in (("shoe", "SHOES"), ("tie", "TIE"), ("sweater", "SWEATER"),
                    ("sweatshirt", "SWEATER"), ("hoodie", "SWEATER"),
                    ("jumper", "SWEATER"), ("sport coat", "JACKET"), ("sports coat", "JACKET"),
                    ("coat", "COAT"), ("overcoat", "COAT"),
                    ("topcoat", "COAT"), ("peacoat", "COAT"), ("raincoat", "COAT"),
                    ("overshirt", "JACKET"), ("t-shirt", "SHIRT"), ("blazer", "JACKET"),
                    ("jacket", "JACKET"), ("shirt", "SHIRT"), ("tee", "SHIRT"),
                    ("oxford", "SHIRT"), ("polo", "SHIRT"), ("pants", "PANTS"),
                    ("chino", "PANTS"), ("trouser", "PANTS"),
                    ("jean", "JEANS"), ("suit", "SUIT"), ("cardigan", "CARDIGAN")):
        # word start only, so "steel pants" is PANTS, not SHIRT via "tee"
        if re.search(rf"(?<![a-z]){kw}", n):
            return lab
    return "PIECE"


def text_color(hexv):
    r, g, b = hex_to_rgb(hexv)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return (22, 22, 22) if lum > 150 else (255, 255, 255)


def wrap(draw, txt, f, maxw):
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def footer(d, W, H, txt="color-match-menswear"):
    d.text((W - 22, H - 28), txt, font=font(17), fill=(110, 110, 116), anchor="rs")


def card_single(color, out):
    W, H = 1000, 700
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    sw = 380
    d.rectangle([40, 50, 40 + sw, 50 + sw], fill=color["hex"], outline=(130, 130, 138))
    tx = 470
    d.text((tx, 60), color["name"].upper(), font=font(52, bold=True), fill=TCOL)
    d.text((tx, 132), f"{color['family'].upper()} FAMILY", font=font(23), fill=DIM)
    d.text((tx, 178), color["hex"], font=font(30, bold=True), fill=INK)
    body = font(23)
    yy = 238
    for label, fill in (("SOLD AS", WARN), ("LOOKS LIKE", DIM),
                        ("PAIRS WITH", GOOD), ("AVOID", BAD)):
        d.text((tx, yy), label, font=font(20, bold=True), fill=fill)
        yy += 30
        text = color["looks"] if label == "LOOKS LIKE" else (
            color["pairs"] if label == "PAIRS WITH" else (
                color["avoid"] if label == "AVOID" else color["sold_as"] or color["name"]))
        for ln in wrap(d, text, body, 468):
            d.text((tx, yy), ln, font=body, fill=TCOL)
            yy += 30
        yy += 10
    footer(d, W, H)
    img.save(out)
    print(out)


def verdict_color(verdict):
    v = verdict.strip().upper()
    if v.startswith("YES"):
        return GOOD
    if v.startswith("NO"):
        return BAD
    if v.startswith("FIX"):
        return WARN
    return DIM


def card_combo(garbs, title, verdict, swap, out, mods=None, add=None):
    mods = mods or {}
    n = len(garbs)
    box_w, gap, margin = 290, 28, 40
    W = margin * 2 + n * box_w + (n - 1) * gap
    tv = Image.new("RGB", (10, 10))
    td = ImageDraw.Draw(tv)
    vf, sf = font(21, bold=True), font(20, bold=True)
    vlines = wrap(td, verdict or "", vf, W - 2 * margin) if verdict else []
    vh = len(vlines) * 28
    # "SWAP TO:" (replace a piece) and/or "ADD:" (FIX: add a contrast piece)
    actions = []
    for lab, txt in (("SWAP TO:", swap), ("ADD:", add)):
        if txt:
            lw = td.textlength(lab, font=sf)
            actions.append((lab, wrap(td, txt, sf, W - 2 * margin - lw - 10)))
    sh = sum(4 + len(lines) * 27 for _, lines in actions)
    text_end = 92 + vh + sh
    box_y = max(162, text_end + 34)
    H = box_y + box_w + 66
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((margin, 28), (title or "OUTFIT CHECK").upper(), font=font(34, bold=True), fill=TCOL)
    yy = 92
    if verdict:
        vcol = verdict_color(verdict)
        for ln in vlines:
            d.text((margin, yy), ln, font=vf, fill=vcol)
            yy += 28
    for lab, lines in actions:
        yy += 4
        d.text((margin, yy), lab, font=sf, fill=GOOD)
        swx = margin + d.textlength(lab, font=sf) + 10
        for ln in lines:
            d.text((swx, yy), ln, font=sf, fill=TCOL)
            yy += 27
    for i, g in enumerate(garbs):
        x = margin + i * (box_w + gap)
        y = box_y
        label = garment_label(g.get("spec", g["name"]))
        eff_hex, modded = shade_for(g, label, mods)
        d.text((x, y - 26), label, font=font(18, bold=True), fill=DIM)
        d.rectangle([x, y, x + box_w, y + box_w], fill=eff_hex, outline=(130, 130, 138))
        tc = text_color(eff_hex)
        d.text((x + box_w / 2, y + 24), g["name"].upper(), font=font(26, bold=True),
               fill=tc, anchor="ma")
        d.text((x + box_w / 2, y + box_w - 34), eff_hex, font=font(20, bold=True),
               fill=tc, anchor="ms")
    footer(d, W, H)
    img.save(out)
    print(out)


def rgb_to_lab(rgb):
    """sRGB (0-255) -> CIELAB (D65)."""
    def lin(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(v) for v in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(rgb1, rgb2):
    """CIE76 color difference: ~2 is barely visible, ~10 clearly different shade."""
    return math.dist(rgb_to_lab(rgb1), rgb_to_lab(rgb2))


# A measured color within this many delta-E of a dictionary color counts as a close match.
CLOSE_MATCH_DE = 25


def nearest_named(rgb, colors):
    best, bestd = None, 1e9
    for c in colors.values():
        dist = delta_e(rgb, hex_to_rgb(c["hex"]))
        if dist < bestd:
            bestd, best = dist, c
    return best, bestd


# ---------------------------------------------------------------- verdict rules
# Role of each color in an outfit. Everything not listed is a "color": loud if its
# measured chroma is high; warm, cool or either by the lists below.
UNIVERSAL = {"navy", "midnight", "charcoal", "graphite", "gunmetal", "heather grey",
             "white", "off-white", "black", "denim"}
WARM_NEUTRAL = {"olive", "olive grey", "tan", "khaki", "camel", "cream", "ivory", "ecru",
                "espresso", "taupe"}
BRIDGE = {"stone", "sage", "greige"}
CONTRAST = {"white", "off-white", "cream", "ivory", "ecru", "heather grey"}
# Warmth only matters for colors that clearly lean one way; the rest go with either.
COOL = {"steel", "powder", "sky", "slate", "cornflower", "cobalt", "lavender"}
WARM_FAMILIES = {"Orange", "Yellow", "Brown"}
WARM = {"burgundy", "oxblood", "wine", "brick", "maroon"}
LOUD_CHROMA = 35   # CIELAB chroma; mustard ~51, burgundy ~24, navy ~12
# Read as statement colors even though the measured swatch is muted.
LOUD_ALWAYS = {"royal", "turquoise"}


def classify(entry):
    """-> (role, warmth, loud). role: universal | warm-neutral | bridge | color."""
    _, a, b = rgb_to_lab(hex_to_rgb(entry["hex"]))
    chroma = math.hypot(a, b)
    name = entry["name"].lower()
    if name in UNIVERSAL:
        return "universal", "any", False
    if name in BRIDGE:
        return "bridge", "any", False
    if name in WARM_NEUTRAL:
        return "warm-neutral", "warm", False
    if name in COOL:
        warmth = "cool"
    elif name in WARM or entry["family"] in WARM_FAMILIES:
        warmth = "warm"
    else:
        warmth = "any"
    return "color", warmth, chroma >= LOUD_CHROMA or name in LOUD_ALWAYS


def _names_in(text, name):
    """Whole-name mention, not inside hyphenated words ("black-tie" is not black)."""
    return re.search(rf"(?<![a-z-]){re.escape(name.lower())}(?![a-z-])", text.lower()) is not None


def check_outfit(pieces):
    """Apply the SKILL.md verdict rules in order. pieces: resolved entries.
    Returns (verdict, rule_number, reason)."""
    info = [(p, *classify(p)) for p in pieces]
    names = [p["name"] for p in pieces]
    # 1. avoid list (head-to-toe advice is left to rule 4)
    for p in pieces:
        avoid = p.get("avoid", "")
        if "head-to-toe" in avoid.lower():
            continue
        for q in pieces:
            if q is not p and q["name"] != p["name"] and _names_in(avoid, q["name"]):
                return "NO", 1, f"{p['name']} lists {q['name']} under avoid-with ({avoid})"
    # 2. two loud colors with no neutral in the outfit
    loud = [p["name"] for p, role, w, l in info if l]
    has_neutral = any(role != "color" for _, role, _, _ in info)
    if len(loud) >= 2 and not has_neutral:
        return "NO", 2, f"two loud colors ({' + '.join(loud)}) and no neutral piece"
    # 3. warmth clash among pieces that are not universal neutrals or bridges
    warm = [p["name"] for p, role, w, _ in info if role in ("color", "warm-neutral") and w == "warm"]
    cool = [p["name"] for p, role, w, _ in info if role == "color" and w == "cool"]
    if warm and cool:
        return "NO", 3, f"warmth clash: {', '.join(cool)} (cool) vs {', '.join(warm)} (warm)"
    # 4. head-to-toe one family with no contrast piece
    fams = {p["family"] for p in pieces}
    if len(fams) == 1 and len(pieces) >= 2 and not any(n.lower() in CONTRAST for n in names) \
            and "Custom" not in fams:
        return "FIX", 4, f"head-to-toe {pieces[0]['family'].lower()} with no contrast piece"
    # 5. nothing clashes
    return "YES", 5, "no rule fired"


def describe_pieces(garbs, mods):
    """One line per garment: label, name, card hex (garment-adjusted), role."""
    lines = []
    for g in garbs:
        label = garment_label(g.get("spec", g["name"]))
        eff_hex, _ = shade_for(g, label, mods)
        role, warmth, loud = classify(g)
        tag = role if role != "color" else \
            f"{'loud' if loud else 'quiet'} color, {'either warmth' if warmth == 'any' else warmth}"
        lines.append(f"{label:<8} {g['name']:<16} {eff_hex}  {tag}")
    return lines


def _clusters(im, box=None):
    img = im if box is None else im.crop(box)
    q = img.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()
    counts = Counter({idx: cnt for cnt, idx in q.getcolors(maxcolors=1 << 20)})
    total = sum(counts.values())
    return [(cnt / total, tuple(pal[idx * 3:idx * 3 + 3]))
            for idx, cnt in counts.most_common()]


def cmd_photo(path, out, colors):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = im.resize((256, 256))
    W, H = im.size
    full = _clusters(im)
    center = _clusters(im, (int(W * 0.15), int(H * 0.15),
                            int(W * 0.85), int(H * 0.85)))

    def show(tag, clusters):
        print(f"{tag}:")
        for share, rgb in clusters:
            hx = "#%02X%02X%02X" % rgb
            n, dist = nearest_named(rgb, colors)
            print(f"  {share * 100:4.1f}%  {hx}  -> {n['name']} (dE {dist:.0f})")

    show("FULL FRAME", full)
    show("CENTER 70%", center)
    s1, c1 = full[0]
    s2, c2 = center[0]
    pri = c1 if s1 >= s2 else c2
    share = max(s1, s2)
    entry, dist = nearest_named(pri, colors)
    agree = nearest_named(c1, colors)[0]["name"] == nearest_named(c2, colors)[0]["name"]
    # coherence: a real garment fills the frame with near-neighbor tones; a mixed
    # scene (car, shelves) spreads across unrelated named colors.
    coherent = len({nearest_named(rgb, colors)[0]["name"] for _, rgb in full[:3]}) == 1
    if coherent:
        if share >= 0.20 and dist <= CLOSE_MATCH_DE:
            conf = "HIGH"
        else:
            conf = "MEDIUM"
    elif agree and share >= 0.30 and dist <= CLOSE_MATCH_DE:
        conf = "MEDIUM"
    else:
        conf = "LOW"
    hx = "#%02X%02X%02X" % pri
    print(f"DOMINANT: {hx} -> {entry['name']} "
          f"(share {share * 100:.0f}%, dE {dist:.0f}, frame/center agree={agree}, "
          f"coherent={coherent})")
    print(f"CONFIDENCE: {conf}")
    if conf == "LOW":
        print("DEFER TO VISION: frame is mixed or the garment is not the largest region.")
        print("Run vision analysis on the photo; name the color from the visual description,")
        print("then reconcile the measured hex from the vision-identified garment region.")
    elif conf == "MEDIUM":
        print("NOTE: moderate confidence - vision check recommended before naming the color.")
    card = dict(entry)
    card["hex"] = hx
    card_single(card, out)


def main():
    ap = argparse.ArgumentParser(description="Menswear color swatch cards")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("single", help="one big swatch card")
    p1.add_argument("name")
    p1.add_argument("-o", "--out", default=None)
    p2 = sub.add_parser("combo", help="combo sheet")
    p2.add_argument("-t", "--title", default=None)
    p2.add_argument("-v", "--verdict", default=None)
    p2.add_argument("-s", "--swap", default=None, help="SWAP TO line; mandatory for NO")
    p2.add_argument("-a", "--add", default=None, help="ADD line; a FIX needs --add or --swap")
    p2.add_argument("-o", "--out", default=None)
    p2.add_argument("garbs", nargs="+", help="garment name, or Name#HEX")
    p3 = sub.add_parser("list", help="list dictionary names")
    p3.add_argument("family", nargs="?", default=None)
    p5 = sub.add_parser("check", help="verdict for 2-4 garments by the SKILL.md rules")
    p5.add_argument("garbs", nargs="+", help="garment name, or Name#HEX")
    p4 = sub.add_parser("photo", help="measure a garment photo -> nearest named color")
    p4.add_argument("img")
    p4.add_argument("-o", "--out", default=None)
    args = ap.parse_args()

    colors = load_colors()
    mods = load_modifiers()

    if args.cmd == "list":
        fams = sorted(set(c["family"] for c in colors.values()))
        if args.family:
            fams = [f for f in fams if f.lower() == args.family.lower()]
        for f in fams:
            names = sorted(c["name"] for c in colors.values() if c["family"] == f)
            print(f"{f}: {', '.join(names)}")
        return

    # time_ns keeps back-to-back renders (one card per option) from overwriting each other
    if args.cmd == "check":
        if not 2 <= len(args.garbs) <= 4:
            raise SystemExit("check takes 2-4 garments")
        garbs = [resolve(g, colors) for g in args.garbs]
        for ln in describe_pieces(garbs, mods):
            print(ln)
        verdict, rule, why = check_outfit(garbs)
        print(f"VERDICT: {verdict} (rule {rule}: {why})")
        return

    out = args.out or os.path.join(os.getcwd(), f"swatch-{args.cmd}-{time.time_ns()}.png")
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    if args.cmd == "single":
        card_single(resolve(args.name, colors), out)
    elif args.cmd == "combo":
        if not 2 <= len(args.garbs) <= 4:
            raise SystemExit("combo takes 2-4 garments")
        v = (args.verdict or "").strip().upper()
        if v.startswith("NO") and not args.swap:
            print("WARNING: NO verdict without --swap; the template requires 'Swap to:'.",
                  file=sys.stderr)
        elif v.startswith("FIX") and not (args.add or args.swap):
            print("WARNING: FIX verdict without --add or --swap; the template requires one.",
                  file=sys.stderr)
        garbs = [resolve(g, colors) for g in args.garbs]
        for ln in describe_pieces(garbs, mods):
            print(ln)
        card_combo(garbs, args.title, args.verdict, args.swap, out, mods, add=args.add)
    elif args.cmd == "photo":
        cmd_photo(args.img, out, colors)


if __name__ == "__main__":
    main()
