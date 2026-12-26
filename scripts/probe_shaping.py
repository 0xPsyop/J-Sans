#!/usr/bin/env python3
"""Quick HarfBuzz shaping probe for built Epstein Sans binaries."""
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

path = Path(sys.argv[1] if len(sys.argv) > 1 else "font/binaries/EpsteinSans-Regular.ttf")
raw = path.read_bytes()
f = TTFont(path)
face = hb.Face(raw)
font = hb.Font(face)
print("features:", sorted({r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}))
print("names:", [(i, f["name"].getDebugName(i)) for i in (1, 2, 4, 6, 13)])


def shape(text, feats=None):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, feats or {})
    return " ".join(f.getGlyphName(i.codepoint) for i in b.glyph_infos)


cases = [
    ("The meeting is tomorrow", {}),
    ("The meeting is tomorrow", {"calt": 0}),
    ("The meeting is tomorrow", {"ss01": 1}),
    ("Hello. We should go tomorrow.", {"calt": 0}),
    ("Hello. We should go tomorrow.", {"calt": 0, "ss01": 1}),
    ("Monday morning is fine", {"calt": 0, "ss01": 1}),
    ("NASA meeting is fine", {"calt": 0, "ss01": 1}),
    ("no, we should discuss this", {"calt": 0}),
    ("no, we should discuss this", {"calt": 0, "ss02": 1}),
    ("I am absolutely sure with him", {"calt": 0, "ss04": 1}),
    ("I'm here, dont worry", {"calt": 0}),
    ("I'm here, dont worry", {"calt": 0, "ss03": 1}),
    ("its fine, were ready", {"calt": 0, "ss03": 1}),
    ("call me.. when free", {"calt": 0, "ss05": 1}),
    ("call me, when free", {"calt": 0, "ss05": 1}),
    ("3.14 is pi", {"calt": 0, "ss05": 1}),
]
for text, feats in cases:
    print(repr(text), feats, "->", shape(text, feats))
