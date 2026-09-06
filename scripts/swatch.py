#!/usr/bin/env python3
"""swatch.py - render menswear color swatch cards as PNGs.

Reads the color dictionary from ../references/colors.md (single source of truth).

Commands:
  single NAME [-o OUT]            one big swatch card with facts
  combo [OPTIONS] GARB [GARB..]   combo sheet (2-4 garments)
  photo IMG [-o OUT]              measure a garment photo -> nearest named color + card
  list [FAMILY]                   list dictionary names

Garment spec: "Name" resolves through the dictionary; "Name#HEX" overrides the color.
Labels (JACKET / SHIRT / PANTS / ...) are auto-detected from the garment name.

Examples:
  python3 swatch.py single "Mustard" -o /tmp/mustard.png
  python3 swatch.py combo -t "Office" -v "NO - too loud together" -s "white or light blue shirt" \
      "Mustard shirt" "Royal blue suit" -o /tmp/combo.png
  python3 swatch.py photo /tmp/jacket.jpg -o /tmp/yourjacket.png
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

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"]

BG, TCOL, DIM = (28, 28, 32), (235, 235, 235), (168, 168, 175)
INK = (120, 200, 255)
GOOD, BAD, WARN = (120, 220, 150), (236, 108, 96), (242, 190, 92)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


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
    if key in colors:
        c = dict(colors[key])
        c["spec"] = spec
        return c
    for k, v in colors.items():
        if key in k or k in key:
            c = dict(v)
            c["spec"] = spec
            return c
    names = ", ".join(sorted(set(c["name"] for c in colors.values())))
    raise SystemExit(f"unknown color: {spec!r}. Known: {names}")


def hex_to_rgb(h):
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def garment_label(name):
    n = name.lower()
    for kw, lab in (("shoe", "SHOES"), ("tie", "TIE"), ("sweater", "SWEATER"),
                    ("jumper", "SWEATER"), ("coat", "COAT"), ("blazer", "JACKET"),
                    ("jacket", "JACKET"), ("shirt", "SHIRT"), ("tee", "SHIRT"),
                    ("oxford", "SHIRT"), ("polo", "SHIRT"), ("pants", "PANTS"),
                    ("chino", "PANTS"), ("trouser", "PANTS"),
                    ("jean", "JEANS"), ("suit", "SUIT"), ("cardigan", "CARDIGAN")):
        if kw in n:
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


def card_combo(garbs, title, verdict, swap, out, mods=None):
    mods = mods or {}
    n = len(garbs)
    box_w, gap, margin = 290, 28, 40
    W = margin * 2 + n * box_w + (n - 1) * gap
    tv = Image.new("RGB", (10, 10))
    td = ImageDraw.Draw(tv)
    vf, sf = font(21, bold=True), font(20, bold=True)
    vlines = wrap(td, verdict or "", vf, W - 2 * margin) if verdict else []
    vh = len(vlines) * 28
    slab = "SWAP TO:"
    sw = ""
    if swap:
        slw = td.textlength("SWAP TO:", font=sf)
        sw = wrap(td, swap, sf, W - 2 * margin - slw - 10)
    sh = len(sw) * 27
    text_end = 92 + vh + (4 + sh if swap else 0)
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
    if swap:
        yy += 4
        d.text((margin, yy), slab, font=sf, fill=GOOD)
        swx = margin + d.textlength(slab, font=sf) + 10
        for ln in sw:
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


def nearest_named(rgb, colors):
    r, g, b = rgb
    best, bestd = None, 1e9
    for c in colors.values():
        cr, cg, cb = hex_to_rgb(c["hex"])
        dr, dg, db = r - cr, g - cg, b - cb
        dist = math.sqrt(dr * dr + dg * dg + db * db)
        if dist < bestd:
            bestd, best = dist, c
    return best, bestd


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
            print(f"  {share * 100:4.1f}%  {hx}  -> {n['name']} (dist {dist:.0f})")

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
        if share >= 0.20 and dist <= 100:
            conf = "HIGH"
        else:
            conf = "MEDIUM"
    elif agree and share >= 0.30 and dist <= 100:
        conf = "MEDIUM"
    else:
        conf = "LOW"
    hx = "#%02X%02X%02X" % pri
    print(f"DOMINANT: {hx} -> {entry['name']} "
          f"(share {share * 100:.0f}%, dist {dist:.0f}, frame/center agree={agree}, "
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
    p2.add_argument("-s", "--swap", default=None, help="mandatory for NO/FIX verdicts")
    p2.add_argument("-o", "--out", default=None)
    p2.add_argument("garbs", nargs="+", help="garment name, or Name#HEX")
    p3 = sub.add_parser("list", help="list dictionary names")
    p3.add_argument("family", nargs="?", default=None)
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

    out = args.out or os.path.join(os.getcwd(), f"swatch-{int(time.time())}.png")
    out = os.path.abspath(out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    if args.cmd == "single":
        card_single(resolve(args.name, colors), out)
    elif args.cmd == "combo":
        if not 2 <= len(args.garbs) <= 4:
            raise SystemExit("combo takes 2-4 garments")
        if (args.verdict or "").strip().upper().startswith(("NO", "FIX")) and not args.swap:
            print("WARNING: NO/FIX verdict without --swap; template requires a swap to.", file=sys.stderr)
        card_combo([resolve(g, colors) for g in args.garbs], args.title, args.verdict, args.swap, out, mods)
    elif args.cmd == "photo":
        cmd_photo(args.img, out, colors)


if __name__ == "__main__":
    main()
