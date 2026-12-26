#!/usr/bin/env python3
"""Build all Epstein Sans binaries from the editable UFO source + designspace.

Pipeline:
  1. Generate Adobe feature source from rules/*.json (src/opentype/feature_generator.py)
  2. Generate editable UFO masters + designspace (src/font_builder/ufo_builder.py)
  3. Compile static TTF + OTF instances and the variable [wght] TTF via fontmake
  4. Set OpenType naming/metadata, write WOFF2 browser binaries
  5. Copy licence and release notes

Usage: python scripts/build_font.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "font" / "binaries"
BUILD = BIN / "build"
SOURCE = ROOT / "font" / "source"
DESIGNSPACE = SOURCE / "EpsteinSans.designspace"
OFL = ROOT / "font" / "LICENSE"

VERSION = "1.000"
COPYRIGHT = (
    "Copyright 2015-2020 The Public Sans Project Authors (https://github.com/uswds/public-sans); "
    "Copyright 2026 Epstein Sans contributors. Licensed under the SIL Open Font License, Version 1.1."
)
LICENSE_TEXT = "SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007"
LICENSE_URL = "https://openfontlicense.org/"
DESIGNER = "Epstein Sans Project (base outlines: Public Sans / Libre Franklin lineage)"

STYLES = {
    "Regular": (400, "Regular", "EpsteinSans-Regular", "regular"),
    "Medium": (500, "Medium", "EpsteinSans-Medium", "regular"),
    "Semibold": (600, "SemiBold", "EpsteinSans-Semibold", "regular"),
    "Bold": (700, "Bold", "EpsteinSans-Bold", "bold"),
}


def run(cmd):
    print("+", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.stdout.write(result.stdout[-4000:])
        sys.stderr.write(result.stderr[-4000:])
        raise RuntimeError(f"command failed: {cmd}")
    for line in result.stderr.splitlines():
        if "ERROR" in line or "error:" in line.lower():
            print(" ", line)
    return result


def set_metadata(path: Path, style: str, weight: int, ps_name: str, variable: bool = False):
    font = TTFont(path)
    family = "Epstein Sans"
    subfamily = ("SemiBold" if style == "Semibold" else style) if not variable else "Regular"
    full = f"{family} {style}" if not variable else f"{family} Variable"
    ps = ps_name if not variable else "EpsteinSans[wght]"
    unique = f"{VERSION};EPBS;{ps}"
    records = {
        0: COPYRIGHT,
        1: family,
        2: subfamily,
        3: unique,
        4: full,
        6: ps,
        9: DESIGNER,
        11: "https://openfontlicense.org/",
        13: LICENSE_TEXT,
        14: LICENSE_URL,
        16: family,
        17: subfamily,
    }
    name = font["name"]
    for name_id, value in records.items():
        name.setName(value, name_id, 3, 1, 0x409)
        name.setName(value, name_id, 1, 0, 0)
    # Remove stale Mac/Windows records for IDs we replaced in other platforms.
    for rec in list(name.names):
        if rec.nameID in records and (rec.platformID, rec.platEncID, rec.langID) not in ((3, 1, 0x409), (1, 0, 0)):
            name.removeNames(nameID=rec.nameID, platformID=rec.platformID, platEncID=rec.platEncID, langID=rec.langID)

    os2 = font["OS/2"]
    os2.fsType = 0  # installable / unrestricted embedding
    os2.achVendID = "EPBS"
    if not variable:
        os2.usWeightClass = weight
        os2.fsSelection = (0x0040 if weight >= 600 else 0) | (0x0020 if weight == 400 else 0)
    font["head"].fontRevision = float(VERSION)
    font["head"].macStyle = (font["head"].macStyle & ~1) | ((os2.fsSelection >> 5) & 1)

    # Ensure GSUB smart features are present and active in default script/language.
    assert "GSUB" in font, f"{path} has no GSUB table"
    tags = {rec.FeatureTag for rec in font["GSUB"].table.FeatureList.FeatureRecord}
    expected = {"calt", "ss01", "ss02", "ss03", "ss04", "ss05"}
    assert expected.issubset(tags), f"{path} missing features: {expected - tags}"

    # WOFF2 for browser distribution.
    if path.suffix == ".ttf" and not variable:
        woff2 = BIN / (ps_name + ".woff2")
        font.flavor = "woff2"
        font.save(woff2)
        print("wrote", woff2.relative_to(ROOT))

    font.flavor = None
    font.save(path)
    print("metadata:", path.relative_to(ROOT))


def main():
    BIN.mkdir(parents=True, exist_ok=True)
    if BUILD.exists():
        shutil.rmtree(BUILD)

    run([sys.executable, str(ROOT / "scripts" / "generate_rules.py")])
    run([sys.executable, str(ROOT / "src" / "opentype" / "feature_generator.py")])
    run([sys.executable, str(ROOT / "src" / "font_builder" / "ufo_builder.py")])
    run([sys.executable, "-m", "fontmake", "-m", str(DESIGNSPACE), "-i",
         "-o", "ttf", "otf", "--output-dir", str(BUILD)])
    run([sys.executable, "-m", "fontmake", "-m", str(DESIGNSPACE), "-o", "variable",
         "--output-path", str(BIN / "EpsteinSans[wght].ttf")])

    for style, (weight, _, ps_name, _) in STYLES.items():
        for ext in ("ttf", "otf"):
            src = BUILD / f"{ps_name}.{ext}"
            dst = BIN / f"{ps_name}.{ext}"
            shutil.copyfile(src, dst)
            set_metadata(dst, style, weight, ps_name)

    set_metadata(BIN / "EpsteinSans[wght].ttf", "Variable", 400, "EpsteinSans[wght]", variable=True)
    shutil.copyfile(ROOT / "font" / "source" / "upstream" / "PublicSans-OFL.txt", OFL)
    shutil.rmtree(BUILD)
    print("\nAll binaries built in", BIN.relative_to(ROOT))


if __name__ == "__main__":
    main()
