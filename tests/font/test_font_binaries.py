#!/usr/bin/env python3
"""Typeface integrity, coverage, metrics, naming and weight-master tests."""
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
BIN = ROOT / "font" / "binaries"
SOURCE = ROOT / "font" / "source"
WEIGHTS = {"Regular": 400, "Medium": 500, "Semibold": 600, "Bold": 700}
GSUB_TAGS = {"calt", "ss01", "ss02", "ss03", "ss04", "ss05"}


@pytest.mark.parametrize("style,weight", list(WEIGHTS.items()))
@pytest.mark.parametrize("ext", ["ttf", "otf"])
def test_static_binaries_valid_and_named(style, weight, ext):
    path = BIN / f"JSans-{style}.{ext}"
    assert path.exists() and path.stat().st_size > 10_000
    f = TTFont(path)
    assert {"cmap", "head", "hhea", "hmtx", "OS/2", "name", "GSUB", "GPOS"}.issubset(f.keys())
    assert f["name"].getDebugName(1) == "J Sans"
    assert f["name"].getDebugName(2) == ("SemiBold" if style == "Semibold" else style)
    assert f["name"].getDebugName(4) == f"J Sans {style}"
    assert f["name"].getDebugName(6) == f"JSans-{style}"
    assert f["name"].getDebugName(16) == "J Sans"
    assert f["name"].getDebugName(17) == ("SemiBold" if style == "Semibold" else style)
    assert f["name"].getDebugName(13).startswith("SIL OPEN FONT LICENSE")
    assert "J Sans" in f["name"].getDebugName(0)
    assert f["OS/2"].usWeightClass == weight
    assert f["OS/2"].fsType == 0  # unrestricted installable embedding
    tags = {r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}
    assert GSUB_TAGS.issubset(tags)
    gpos = {r.FeatureTag for r in f["GPOS"].table.FeatureList.FeatureRecord}
    assert {"kern", "mark", "mkmk"}.issubset(gpos)


def test_woff2_browser_binary():
    for style in WEIGHTS:
        path = BIN / f"JSans-{style}.woff2"
        assert path.exists() and path.stat().st_size < 3_000_000
        f = TTFont(path)
        assert f.flavor == "woff2"
        tags = {r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}
        assert GSUB_TAGS.issubset(tags)
    f = TTFont(BIN / "JSans-Regular.woff2")
    t = TTFont(BIN / "JSans-Regular.ttf")
    assert set(f.getBestCmap()) == set(t.getBestCmap())


def test_variable_font():
    path = BIN / "JSans[wght].ttf"
    assert path.exists()
    f = TTFont(path)
    assert "fvar" in f and "gvar" in f
    assert f["name"].getDebugName(1) == "J Sans"
    assert f["name"].getDebugName(2) == "Regular"
    assert f["name"].getDebugName(4) == "J Sans Variable"
    assert f["name"].getDebugName(6) == "JSans-Variable"
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in f["fvar"].axes}
    assert axes["wght"] == (100.0, 400.0, 900.0)
    tags = {r.FeatureTag for r in f["GSUB"].table.FeatureList.FeatureRecord}
    assert GSUB_TAGS.issubset(tags)


def test_comprehensive_latin_coverage():
    f = TTFont(BIN / "JSans-Regular.ttf")
    cmap = f.getBestCmap()
    required = (
        [ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"]
        + [ord(c) for c in ".,;:!?'-“”‘’()[]{}<>/\\@#$%^&*+=-_|~`"]
        + [0x20AC, 0xA3, 0xA5, 0xA2, 0x20B9, 0xB1, 0xD7, 0xF7, 0x2260, 0x2264,
           0x2265, 0x2248, 0x221E, 0x2211, 0x00A7, 0x00B0, 0x00A9, 0x00AE,
           0x2122, 0x2013, 0x2014, 0x2026, 0x2022, 0x2020, 0x2190, 0x2191,
           0x2192, 0x2193, 0x00C0, 0x00C9, 0x00F1, 0x00E5, 0x00DF, 0x0153,
           0x00E6, 0x0301, 0x0300, 0x0302, 0x0308, 0x0327, 0x0328]
    )
    missing = [hex(cp) for cp in required if cp not in cmap]
    assert not missing, f"missing glyphs: {missing}"
    assert len(cmap) >= 560


def test_vertical_metrics_and_kerning_consistency():
    metrics = []
    for style in WEIGHTS:
        f = TTFont(BIN / f"JSans-{style}.ttf")
        metrics.append((f["hhea"].ascent, f["hhea"].descent,
                        f["OS/2"].sTypoAscender, f["OS/2"].sTypoDescender,
                        f["OS/2"].usWinAscent, f["OS/2"].usWinDescent))
        pairs = []
        for lookup in f["GPOS"].table.LookupList.Lookup:
            if lookup.LookupType == 2:
                for st in lookup.SubTable:
                    if st.Format == 1:
                        for i, cov in enumerate(st.Coverage.glyphs):
                            for rec in st.PairSet[i].PairValueRecord:
                                if rec.Value1 and rec.Value1.XAdvance:
                                    pairs.append(rec.Value1.XAdvance)
        assert pairs, f"no kerning pairs in {style}"
    assert len(set(metrics)) == 1, "vertical metrics differ across weights"


def test_weight_masters_are_distinct():
    outlines = {}
    for style in WEIGHTS:
        f = TTFont(BIN / f"JSans-{style}.ttf")
        glyf = f["glyf"]
        outlines[style] = (glyf["a"].compile(glyf)[:80], f["hmtx"]["a"])
    assert len({v[0] for v in outlines.values()}) == 4, "outlines are duplicated across weights"


def test_diacritic_positioning():
    f = TTFont(BIN / "JSans-Regular.ttf")
    font = hb.Font(hb.Face((BIN / "JSans-Regular.ttf").read_bytes()))
    # Precomposed composition where available.
    b = hb.Buffer()
    b.add_str("e\u0301")
    b.guess_segment_properties()
    hb.shape(font, b)
    assert [f.getGlyphName(i.codepoint) for i in b.glyph_infos] == ["eacute"]
    # GPOS mark attachment where no precomposed glyph exists (double acute).
    b = hb.Buffer()
    b.add_str("a\u030B")
    b.guess_segment_properties()
    hb.shape(font, b)
    assert len(b.glyph_infos) == 2
    assert b.glyph_infos[1].codepoint == f.getGlyphID("uni030B")
    assert (b.glyph_positions[1].x_offset, b.glyph_positions[1].y_offset) != (0, 0), "combining mark not positioned"


def test_editable_ufo_sources():
    assert (SOURCE / "JSans.designspace").exists()
    for name in ("Thin", "Regular", "Black"):
        ufo = SOURCE / f"JSans-{name}.ufo"
        assert ufo.is_dir()
        assert (ufo / "features.fea").exists()
        assert len(list((ufo / "glyphs").glob("*.glif"))) > 700
