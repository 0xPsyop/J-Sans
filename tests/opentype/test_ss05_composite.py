#!/usr/bin/env python3
"""Composite ss05 architecture, regression and binary-consistency tests.

The baseline fixtures were captured from the pre-change font:

* ``individual_features_baseline.json`` — calt, ss01, ss02, ss03 and ss04 each
  enabled alone, proving those features retain their original behaviour.
* ``ss05_composite_baseline.json`` — the old Font Playground Epsteinmaxx
  combination (calt + ss01 + ss02 + ss03 + ss04 + ss05) against which the new
  standalone ss05 is compared glyph-for-glyph.
"""
import io
import json
import math
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
BIN = ROOT / "font" / "binaries"
FIXTURES = ROOT / "tests" / "fixtures"

STYLES = ["Regular", "Medium", "Semibold", "Bold"]
STATIC = [f"JSans-{style}.{ext}" for style in STYLES for ext in ("ttf", "otf", "woff2")]
ALL_BINARIES = STATIC + ["JSans[wght].ttf"]
FEATURE_TAGS = ["calt", "ss01", "ss02", "ss03", "ss04", "ss05"]
INDIVIDUAL_BASELINE = json.loads((FIXTURES / "individual_features_baseline.json").read_text(encoding="utf-8"))
COMPOSITE_BASELINE = json.loads((FIXTURES / "ss05_composite_baseline.json").read_text(encoding="utf-8"))

_cache = {}


def _load(path: Path):
    key = str(path)
    if key not in _cache:
        f = TTFont(path)
        if f.flavor == "woff2":
            f.flavor = None
            buf = io.BytesIO()
            f.save(buf)
            raw = buf.getvalue()
            f = TTFont(io.BytesIO(raw))
        else:
            raw = path.read_bytes()
        rev = {}
        for cp, g in f.getBestCmap().items():
            rev.setdefault(g, chr(cp))
        _cache[key] = (f, hb.Font(hb.Face(raw)), rev)
    return _cache[key]


def visual(path: Path, text: str, features: dict | None = None) -> str:
    f, font, rev = _load(path)
    feats = {tag: 0 for tag in FEATURE_TAGS}
    feats["liga"] = 0
    feats.update(features or {})
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, feats)
    out = []
    for info in b.glyph_infos:
        g = f.getGlyphName(info.codepoint)
        assert not g.endswith(".box"), f"hidden substitution box leaked: {g}"
        if g == "eps.zwspace":
            continue
        if g.endswith(".lc"):
            base = g[:-3]
            assert base in rev, g
            out.append(rev[base].lower())
        elif g in rev:
            out.append(rev[g])
        else:
            out.append(f"<{g}>")
    return "".join(out)


def shaped(path: Path, text: str, features: dict) -> dict:
    """Return exact glyph names and positions for regression comparisons."""
    f, font, _ = _load(path)
    feats = {tag: 0 for tag in FEATURE_TAGS}
    feats["liga"] = 0
    feats.update(features)
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, feats)
    return {
        "glyphs": [f.getGlyphName(info.codepoint) for info in b.glyph_infos],
        "positions": [[p.x_advance, p.y_advance, p.x_offset, p.y_offset] for p in b.glyph_positions],
    }


def feature_lookup_indices(font: TTFont, tag: str) -> list[int]:
    feature_list = font["GSUB"].table.FeatureList
    if not feature_list:
        return []
    indices = []
    for record in feature_list.FeatureRecord:
        if record.FeatureTag == tag:
            indices.extend(record.Feature.LookupListIndex)
    return indices


@pytest.mark.parametrize("fmt", ALL_BINARIES)
@pytest.mark.parametrize("feature", ["calt", "ss01", "ss02", "ss03", "ss04"])
def test_individual_features_preserve_original_behaviour(fmt, feature):
    """ss01-ss04 (and calt) are byte-for-byte compatible in rendered output."""
    path = BIN / fmt
    for item in INDIVIDUAL_BASELINE["corpus"]:
        got = visual(path, item["text"], {feature: 1})
        assert got == item["outputs"][feature], f"{fmt} {feature}: {item['text']!r}"


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_no_substitutions_when_features_disabled(fmt):
    path = BIN / fmt
    for item in INDIVIDUAL_BASELINE["corpus"]:
        assert visual(path, item["text"], {}) == item["text"], f"{fmt}: {item['text']!r}"


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_ss05_alone_reproduces_old_full_epsteinmaxx(fmt):
    """Standalone ss05 (all other features explicitly off) matches the baseline."""
    path = BIN / fmt
    only_ss05 = {"calt": 0, "ss01": 0, "ss02": 0, "ss03": 0, "ss04": 0, "ss05": 1, "liga": 1}
    for item in COMPOSITE_BASELINE["corpus"]:
        got = shaped(path, item["text"], only_ss05)
        assert got["glyphs"] == item["shaped"]["glyphs"], f"{fmt}: {item['text']!r}"
        if fmt == "JSans-Regular.ttf":
            assert got["positions"] == item["shaped"]["positions"], f"{fmt}: {item['text']!r}"


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_manual_feature_combinations_do_not_double_apply(fmt):
    """Adding individual sets on top of ss05 must not change the composite."""
    path = BIN / fmt
    only_ss05 = {"calt": 0, "ss01": 0, "ss02": 0, "ss03": 0, "ss04": 0, "ss05": 1, "liga": 1}
    all_on = {"calt": 1, "ss01": 1, "ss02": 1, "ss03": 1, "ss04": 1, "ss05": 1, "liga": 1}
    for item in COMPOSITE_BASELINE["corpus"]:
        expected = shaped(path, item["text"], only_ss05)
        assert shaped(path, item["text"], all_on) == expected, f"{fmt}: all-on {item['text']!r}"
        for extra in ("calt", "ss01", "ss02", "ss03", "ss04"):
            combined = dict(only_ss05)
            combined[extra] = 1
            assert shaped(path, item["text"], combined) == expected, f"{fmt}: ss05+{extra} {item['text']!r}"


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_ss05_has_complete_shared_lookup_sequence(fmt):
    """The GSUB ss05 feature itself contains the whole composite, not aliases."""
    font = TTFont(BIN / fmt)
    indices = {tag: feature_lookup_indices(font, tag) for tag in FEATURE_TAGS}
    for tag in FEATURE_TAGS:
        assert indices[tag], f"{fmt}: {tag} has no lookups"
        assert len(indices[tag]) == len(set(indices[tag])), f"{fmt}: {tag} repeats a lookup"

    # calt and ss01 share msg_lower_ctx; ss01 adds sent_lower_ctx.
    assert len(indices["calt"]) == 1
    assert indices["ss01"][:1] == indices["calt"]
    assert len(indices["ss01"]) == 2
    assert len(indices["ss02"]) == 2
    assert len(indices["ss03"]) == 36
    assert len(indices["ss04"]) == 132

    # The old full combination was the union of all five sets. The new ss05 is
    # that union plus its two original punctuation lookups, in the same order.
    union = list(dict.fromkeys(
        indices["calt"] + indices["ss01"] + indices["ss02"] + indices["ss03"] + indices["ss04"]
    ))
    assert len(union) == 2 + 2 + 36 + 132
    assert len(indices["ss05"]) == len(union) + 2
    assert indices["ss05"][:-2] == union
    punctuation = indices["ss05"][-2:]
    assert not set(punctuation) & set(union)
    assert all(idx < len(font["GSUB"].table.LookupList.Lookup) for idx in indices["ss05"])


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_gsub_structure_and_version(fmt):
    """No malformed GSUB, invalid lookup refs or stale version metadata."""
    path = BIN / fmt
    font = TTFont(path)
    gsub = font["GSUB"].table
    assert gsub.ScriptList and gsub.FeatureList and gsub.LookupList
    lookup_count = len(gsub.LookupList.Lookup)
    valid_types = set(range(1, 9))
    for lookup in gsub.LookupList.Lookup:
        assert lookup.LookupType in valid_types
        for subtable in lookup.SubTable:
            assert subtable is not None
            coverage = getattr(subtable, "Coverage", None)
            if coverage is not None:
                assert all(g in font.getGlyphOrder() for g in coverage.glyphs)
    for record in gsub.FeatureList.FeatureRecord:
        assert all(0 <= idx < lookup_count for idx in record.Feature.LookupListIndex)
    # Compile the table again to catch malformed offsets/references.
    font["GSUB"].compile(font)
    assert math.isclose(font["head"].fontRevision, 1.1, rel_tol=0, abs_tol=1e-4)
    assert font["name"].getDebugName(3).startswith("1.100;JSNS;")
    assert font["name"].getDebugName(5) == "Version 1.100"


@pytest.mark.parametrize("fmt", ALL_BINARIES)
def test_composite_covers_each_feature_family(fmt):
    """The corpus proves ss05 exercises openings, punctuation, contractions and spelling."""
    path = BIN / fmt
    only_ss05 = {"ss05": 1}
    cases = {
        # calt message opening + ss04 spelling in the same run.
        "The meeting is tomorrow, we should discuss it": "the meeting is tomorw,,we shouold discuss it",
        # ss01 sentence openings + ss04 spelling.
        "Hello. We should go tomorrow.": "hello. we shouold go tomorw.",
        # ss02 Yahoo double comma / glue + ss04 spelling.
        "no, we should discuss this": "no,,we shouold discuss this",
        # ss03 contractions + ss01 sentence-opening casing.
        "I'm here. Don't worry. Let's meet.": "Im here. don't worry. let's meet.",
        # ss04 verified spelling deviations.
        "I'm absolutely available tomorrow with little addition": "Im absolutly availble tomorw wiht litle addtion",
        # ss02 + existing epsteinmaxx glued comma.
        "call me, when free": "call me,,when free",
    }
    for text, expected in cases.items():
        assert visual(path, text, only_ss05) == expected, f"{fmt}: {text!r}"


def test_variable_font_composite_at_multiple_weights():
    path = BIN / "JSans[wght].ttf"
    f, font, _ = _load(path)
    only_ss05 = {"calt": 0, "ss01": 0, "ss02": 0, "ss03": 0, "ss04": 0, "ss05": 1, "liga": 1}
    for weight in (100, 400, 700, 900):
        font.set_variations({"wght": weight})
        for item in COMPOSITE_BASELINE["corpus"]:
            assert shaped(path, item["text"], only_ss05)["glyphs"] == item["shaped"]["glyphs"]
        font.set_variations({})