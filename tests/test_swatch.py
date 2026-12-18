"""Tests for scripts/swatch.py. Run: python3 -m pytest tests -q (needs Pillow)."""
import os
import subprocess
import sys

import pytest
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "swatch.py")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import swatch  # noqa: E402


@pytest.fixture(scope="module")
def colors():
    return swatch.load_colors()


def test_dictionary_loads(colors):
    assert len(colors) == 74
    assert len({c["family"] for c in colors.values()}) == 11
    for c in colors.values():
        assert c["sold_as"], c["name"]


def test_modifiers_are_real_overrides(colors):
    for name, mods in swatch.load_modifiers().items():
        assert name in colors, name
        for hexv in mods.values():
            assert hexv != colors[name]["hex"], f"{name}: override equals base hex"


@pytest.mark.parametrize("spec,expected", [
    ("Olive Grey jacket", "Olive Grey"),
    ("Off-White shirt", "Off-White"),
    ("Olive chinos", "Olive"),
    ("Heather grey pants", "Heather Grey"),
    ("Royal blue suit", "Royal"),
    ("bordeaux sweater", "Burgundy"),
    ("heather", "Heather Grey"),
    ("mustard", "Mustard"),
])
def test_resolve(colors, spec, expected):
    assert swatch.resolve(spec, colors)["name"] == expected


def test_resolve_hex_override(colors):
    c = swatch.resolve("Navy suit#123456", colors)
    assert c["hex"] == "#123456" and c["name"] == "Navy suit"


def test_resolve_unknown(colors):
    with pytest.raises(SystemExit):
        swatch.resolve("pink shirt", colors)


@pytest.mark.parametrize("name,label", [
    ("Steel pants", "PANTS"),
    ("Teal shirt", "SHIRT"),
    ("Navy tie", "TIE"),
    ("Indigo jeans", "JEANS"),
    ("Camel overcoat", "COAT"),
    ("Olive overshirt", "JACKET"),
    ("Grey sweatshirt", "SWEATER"),
    ("Camel coat", "COAT"),
    ("Navy sports coat", "JACKET"),
    ("Cream oxford", "SHIRT"),
])
def test_garment_label(name, label):
    assert swatch.garment_label(name) == label


def test_font_fallback_is_scalable(monkeypatch):
    monkeypatch.setattr(swatch, "FONT_CANDIDATES", [])
    monkeypatch.setattr(swatch, "_FONT_CACHE", {})
    monkeypatch.delenv("SWATCH_FONT", raising=False)
    monkeypatch.delenv("SWATCH_FONT_BOLD", raising=False)
    f = swatch.font(40, bold=True)
    assert getattr(f, "size", None) == 40


def test_delta_e_identity_and_order():
    assert swatch.delta_e((10, 20, 30), (10, 20, 30)) == pytest.approx(0)
    near = swatch.delta_e((44, 50, 67), (43, 58, 74))      # navy vs midnight
    far = swatch.delta_e((44, 50, 67), (192, 155, 64))     # navy vs mustard
    assert near < far


def run(*args, cwd):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd,
                          capture_output=True, text=True, check=True)


def test_cli_single_and_combo(tmp_path):
    r = run("single", "Mustard", "-o", "a/m.png", cwd=tmp_path)
    out = r.stdout.strip().splitlines()[-1]
    assert os.path.isabs(out) and os.path.exists(out)
    r = run("combo", "-v", "NO - too loud", "Mustard shirt", "Royal blue suit",
            "-o", "c.png", cwd=tmp_path)
    assert "WARNING" in r.stderr  # NO verdict without --swap
    assert os.path.exists(tmp_path / "c.png")


def test_cli_default_names_do_not_collide(tmp_path):
    a = run("single", "Navy", cwd=tmp_path).stdout.strip()
    b = run("single", "Navy", cwd=tmp_path).stdout.strip()
    assert a != b and os.path.exists(a) and os.path.exists(b)


def test_cli_photo_solid_garment(tmp_path):
    img = tmp_path / "navy.jpg"
    Image.new("RGB", (400, 300), (44, 50, 67)).save(img)
    r = run("photo", str(img), "-o", "p.png", cwd=tmp_path)
    assert "-> Navy" in r.stdout
    assert "CONFIDENCE: HIGH" in r.stdout


def test_cli_photo_mixed_scene_is_low(tmp_path):
    img = Image.new("RGB", (300, 300))
    blocks = [(200, 30, 30), (30, 160, 60), (240, 240, 40), (30, 60, 200)]
    for i, col in enumerate(blocks):
        img.paste(col, (0, i * 75, 300, (i + 1) * 75))
    path = tmp_path / "scene.png"
    img.save(path)
    r = run("photo", str(path), "-o", "p.png", cwd=tmp_path)
    assert "CONFIDENCE: LOW" in r.stdout


@pytest.mark.parametrize("garbs,verdict,rule", [
    (["Mustard shirt", "Navy suit"], "YES", 5),
    (["Mustard shirt", "Black jeans"], "NO", 1),
    (["Mustard shirt", "Royal blue suit"], "NO", 2),
    (["Mustard shirt", "Royal blue suit", "White tee"], "YES", 5),
    (["Steel shirt", "Camel jacket", "Olive chinos"], "NO", 3),
    (["Olive chinos", "Khaki shirt"], "FIX", 4),
    (["Olive chinos", "Khaki shirt", "White tee"], "YES", 5),
    (["Burgundy sweater", "Crimson shirt"], "NO", 1),
    (["Stone jacket", "Pastel Pink shirt"], "NO", 1),
    (["Hunter sweater", "Tan chinos"], "YES", 5),
    (["Denim jacket", "White tee", "Black jeans"], "YES", 5),  # "black-tie" is not black
    # Hermes's live test: olive grey chinos + cream oxford, four jacket options
    (["Olive Grey chinos", "Cream oxford", "Navy jacket"], "YES", 5),
    (["Olive Grey chinos", "Cream oxford", "Tan jacket"], "YES", 5),
    (["Olive Grey chinos", "Cream oxford", "Camel jacket"], "YES", 5),
    (["Olive Grey chinos", "Cream oxford", "Burgundy jacket"], "YES", 5),
])
def test_check_outfit(colors, garbs, verdict, rule):
    v, r, _ = swatch.check_outfit([swatch.resolve(g, colors) for g in garbs])
    assert (v, r) == (verdict, rule)


def test_cli_check_prints_card_hex_and_verdict(tmp_path):
    out = run("check", "Navy jacket", "Olive Grey chinos", cwd=tmp_path).stdout
    assert "#41506B" in out          # garment-adjusted navy jacket, not base #2C3243
    assert "#575140" in out          # olive grey pants modifier
    assert out.strip().splitlines()[-1].startswith("VERDICT: YES")


def test_cli_combo_prints_card_hex_then_path(tmp_path):
    lines = run("combo", "Navy jacket", "Cream oxford", "-o", "c.png",
                cwd=tmp_path).stdout.strip().splitlines()
    assert "#41506B" in lines[0] and os.path.isabs(lines[-1])


def test_cli_fix_accepts_add_and_no_requires_swap(tmp_path):
    r = run("combo", "-v", "FIX - no contrast", "-a", "white tee",
            "Olive chinos", "Khaki shirt", "-o", "f.png", cwd=tmp_path)
    assert "WARNING" not in r.stderr
    r = run("combo", "-v", "FIX - no contrast", "Olive chinos", "Khaki shirt",
            "-o", "f2.png", cwd=tmp_path)
    assert "WARNING" in r.stderr
    r = run("combo", "-v", "NO - clash", "-a", "white tee", "Mustard shirt", "Black jeans",
            "-o", "n.png", cwd=tmp_path)
    assert "WARNING" in r.stderr     # NO needs Swap to, Add alone is not enough
