#!/usr/bin/env python3
"""Build editable UFO masters and a designspace from the upstream OFL variable font.

Upstream: Public Sans (OFL-1.1, no Reserved Font Name) variable [wght] 100-900.
The instantiated masters remain fully editable UFO sources with quadratic outlines,
metrics, kerning, GPOS mark positioning and OpenType feature source.
"""
from __future__ import annotations

import shutil
from pathlib import Path

import defcon
from fontTools.pens.basePen import BasePen
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.filterPen import DecomposingFilterPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "opentype"))
from rule_index import helper_glyph_specs

ROOT = Path(__file__).resolve().parent.parent.parent
UPSTREAM = ROOT / "font" / "source" / "upstream" / "PublicSans-wght.ttf"
SOURCE = ROOT / "font" / "source"
FEATURES = ROOT / "font" / "features" / "EpsteinSans.fea"

FAMILY = "Epstein Sans"
POSTSCRIPT_PREFIX = "EpsteinSans"

# Master weights span the full upstream axis; static instances are interpolated.
MASTERS = {
    100: ("EpsteinSans-Thin.ufo", "Thin"),
    400: ("EpsteinSans-Regular.ufo", "Regular"),
    900: ("EpsteinSans-Black.ufo", "Black"),
}
INSTANCES = {
    400: ("Regular", "Regular", "EpsteinSans-Regular"),
    500: ("Medium", "Medium", "EpsteinSans-Medium"),
    600: ("Semibold", "SemiBold", "EpsteinSans-Semibold"),
    700: ("Bold", "Bold", "EpsteinSans-Bold"),
}


class ExactCubicPen(BasePen):
    """Degree-elevate TrueType quadratics to cubics without approximation.

    Guy Hashim/BasePen._qCurveToOne elevates each quadratic segment to exactly
    one cubic segment, keeping master point structures identical for interpolation
    and giving UFO cubic outlines that compile cleanly to CFF (OTF) and glyf (TTF).
    """
    def __init__(self, outPen, glyphSet=None):
        super().__init__(glyphSet)
        self._out = outPen

    def _moveTo(self, pt):
        self._out.moveTo(pt)

    def _lineTo(self, pt):
        self._out.lineTo(pt)

    def _curveToOne(self, pt1, pt2, pt3):
        self._out.curveTo(pt1, pt2, pt3)

    def _closePath(self):
        self._out.closePath()

    def _endPath(self):
        self._out.endPath()


class _DrawableGlyph:
    """Adapter so DecomposingFilterPen can draw TrueType component glyphs."""
    def __init__(self, glyph, glyf_table):
        self.glyph = glyph
        self.glyf_table = glyf_table

    def draw(self, pen):
        self.glyph.draw(pen, self.glyf_table)


def ttf_to_ufo(ttf: TTFont, ufo_path: Path, weight: int, style_name: str, ps_name: str):
    if ufo_path.exists():
        shutil.rmtree(ufo_path)
    font = defcon.Font()
    font.info.familyName = FAMILY
    font.info.styleName = style_name
    font.info.unitsPerEm = ttf["head"].unitsPerEm
    font.info.ascender = ttf["hhea"].ascent
    font.info.descender = ttf["hhea"].descent
    font.info.capHeight = ttf["OS/2"].sCapHeight
    font.info.xHeight = ttf["OS/2"].sxHeight
    font.info.versionMajor = 1
    font.info.versionMinor = 0
    font.info.copyright = (
        "Copyright 2015-2020 The Public Sans Project Authors (https://github.com/uswds/public-sans); "
        "Copyright 2026 Epstein Sans contributors. Licensed under the SIL Open Font License, Version 1.1."
    )
    font.info.trademark = ""
    font.info.openTypeNameDesigner = "Epstein Sans Project (base design: Public Sans / Libre Franklin lineage)"
    font.info.openTypeNameDescription = (
        "A corpus-derived experimental sans-serif with OpenType stylistic profiles. "
        "Base outlines from Public Sans (OFL-1.1)."
    )
    font.info.openTypeOS2WeightClass = weight
    font.info.openTypeOS2WidthClass = 5
    font.info.openTypeOS2Type = []
    font.info.openTypeHheaAscender = ttf["hhea"].ascent
    font.info.openTypeHheaDescender = ttf["hhea"].descent
    font.info.openTypeHheaLineGap = ttf["hhea"].lineGap
    font.info.openTypeOS2TypoAscender = ttf["OS/2"].sTypoAscender
    font.info.openTypeOS2TypoDescender = ttf["OS/2"].sTypoDescender
    font.info.openTypeOS2TypoLineGap = ttf["OS/2"].sTypoLineGap
    font.info.openTypeOS2WinAscent = ttf["OS/2"].usWinAscent
    font.info.openTypeOS2WinDescent = ttf["OS/2"].usWinDescent
    font.info.openTypeOS2Selection = []
    font.info.openTypeVheaVertTypoAscender = ttf["hhea"].ascent
    font.info.openTypeVheaVertTypoDescender = ttf["hhea"].descent
    font.info.openTypeNameUniqueID = f"1.000;EPBS;{ps_name}"
    font.info.openTypeNameLicense = "SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007"
    font.info.openTypeNameLicenseURL = "https://openfontlicense.org/"

    cmap = ttf.getBestCmap()
    unicodes: dict[str, list[int]] = {}
    for cp, gname in cmap.items():
        unicodes.setdefault(gname, []).append(cp)

    glyf = ttf["glyf"]
    hmtx = ttf["hmtx"]
    drawable = {name: _DrawableGlyph(glyf[name], glyf) for name in glyf.keys()}
    for gname in ttf.getGlyphOrder():
        g = defcon.Glyph()
        g.name = gname
        g.width = hmtx[gname][0]
        g.leftMargin = hmtx[gname][1] if gname in glyf else 0
        if gname in unicodes:
            g.unicodes = unicodes[gname]
        if gname in glyf:
            # BasePen._qCurveToOne performs an exact quadratic->cubic degree
            # elevation (one cubic per quadratic), preserving point-for-point
            # compatibility across masters for interpolation while allowing the
            # same UFO source to compile to both glyf (TTF) and CFF (OTF).
            decomposer = DecomposingFilterPen(
                ExactCubicPen(SegmentToPointPen(g.getPointPen()), glyf), drawable
            )
            glyf[gname].draw(decomposer, glyf)
        font.insertGlyph(g)

    # Hidden helper glyphs referenced only by OpenType GSUB (never in cmap).
    for helper, copy_from in helper_glyph_specs(cmap).items():
        h = defcon.Glyph()
        h.name = helper
        if copy_from and copy_from in font:
            src = font[copy_from]
            h.width = src.width
            h.leftMargin = src.leftMargin
            src.drawPoints(h.getPointPen())
        else:
            h.width = 0
            h.leftMargin = 0
        font.insertGlyph(h)

    # Kerning from GPOS pair-positioning (first adjustment of each pair).
    if "GPOS" in ttf:
        kern_pairs = {}
        for lookup in ttf["GPOS"].table.LookupList.Lookup:
            if lookup.LookupType != 2:
                continue
            for st in lookup.SubTable:
                if st.Format != 1:
                    continue
                for i, cov in enumerate(st.Coverage.glyphs):
                    ps = st.PairSet[i]
                    for rec in ps.PairValueRecord:
                        if rec.Value1 and rec.Value1.XAdvance:
                            kern_pairs[(cov, rec.SecondGlyph)] = rec.Value1.XAdvance
        font.kerning.update(kern_pairs)

    font.features.text = FEATURES.read_text(encoding="utf-8")
    add_extra_symbols(font)
    restore_mark_anchors(font, ttf)
    font.lib["com.github.googlei18n.ufo2ft.featureWriters"] = [
        {"module": "ufo2ft.featureWriters", "class": "KernFeatureWriter", "options": {}},
        {"module": "ufo2ft.featureWriters", "class": "MarkFeatureWriter", "options": {}},
    ]
    font.save(ufo_path, formatVersion=3)
    return ufo_path


def add_extra_symbols(font: defcon.Font):
    """Add common directional arrows absent from the upstream Latin set.

    Identical contour point structures in every master keep interpolation valid.
    """
    codepoints = {"arrowleft": 0x2190, "arrowright": 0x2192, "arrowup": 0x2191, "arrowdown": 0x2193}
    polys = {
        "arrowleft": [(880, 880), (480, 880), (480, 620), (160, 1000), (480, 1380), (480, 1120), (880, 1120)],
        "arrowright": [(120, 880), (520, 880), (520, 620), (840, 1000), (520, 1380), (520, 1120), (120, 1120)],
        "arrowup": [(700, 160), (640, 160), (640, 640), (380, 640), (700, 960), (1020, 640), (760, 640), (760, 160)],
        "arrowdown": [(640, 1840), (700, 1840), (700, 1360), (960, 1360), (640, 1040), (320, 1360), (580, 1360), (580, 1840)],
    }
    for name, cp in codepoints.items():
        if name in font:
            continue
        g = defcon.Glyph()
        g.name = name
        g.unicodes = [cp]
        g.width = 1000
        pen = g.getPointPen()
        pen.beginPath()
        for pt in polys[name]:
            pen.addPoint(pt, segmentType="line")
        pen.endPath()
        font.insertGlyph(g)


def restore_mark_anchors(font: defcon.Font, upstream: TTFont):
    """Reconstruct UFO anchors from upstream GPOS mark/mkmk lookups.

    ufo2ft's mark feature writer then regenerates accurate `mark` and `mkmk`
    GPOS tables from the editable UFO source, preserving diacritic placement.
    """
    if "GPOS" not in upstream:
        return
    gpos = upstream["GPOS"].table
    mark_features = {fr.FeatureTag for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag in ("mark", "mkmk")}
    if not mark_features:
        return
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag not in mark_features:
            continue
        for idx in fr.Feature.LookupListIndex:
            lookup = gpos.LookupList.Lookup[idx]
            for st in lookup.SubTable:
                if st.LookupType == 4 and getattr(st, "Format", None) == 1:
                    marks = st.MarkCoverage.glyphs
                    bases = st.BaseCoverage.glyphs
                    for mi, mark in enumerate(marks):
                        if mark not in font:
                            continue
                        cls = st.MarkArray.MarkRecord[mi].Class
                        # ufo2ft mark writer expects '_'-prefixed anchors on mark glyphs.
                        if not any(x.name.startswith("_") for x in font[mark].anchors):
                            font[mark].anchors = [{"name": "_" + mark, "x": 0, "y": 0}]
                        for bi, base in enumerate(bases):
                            if base not in font:
                                continue
                            a = st.BaseArray.BaseRecord[bi].BaseAnchor[cls]
                            if a is None:
                                continue
                            font[base].anchors = [
                                x for x in font[base].anchors if x.name != mark
                            ] + [{"name": mark, "x": a.XCoordinate, "y": a.YCoordinate}]
                elif st.LookupType == 6 and getattr(st, "Format", None) == 1:
                    marks1 = st.Mark1Coverage.glyphs
                    marks2 = st.Mark2Coverage.glyphs
                    for m1i, m1 in enumerate(marks1):
                        if m1 not in font:
                            continue
                        cls = st.Mark1Array.MarkRecord[m1i].Class
                        name = "mkmk_" + m1
                        if not any(x.name == "_" + name for x in font[m1].anchors):
                            font[m1].anchors = [{"name": "_" + name, "x": 0, "y": 0}]
                        for m2i, m2 in enumerate(marks2):
                            if m2 not in font:
                                continue
                            a = st.Mark2Array.Mark2Record[m2i].Mark2Anchor[cls]
                            if a is None:
                                continue
                            font[m2].anchors = [
                                x for x in font[m2].anchors if x.name != name
                            ] + [{"name": name, "x": a.XCoordinate, "y": a.YCoordinate}]


def write_designspace():
    text = f'''<?xml version="1.0" encoding="UTF-8"?>
<designspace format="5.0">
  <axes>
    <axis tag="wght" name="Weight" minimum="100" maximum="900" default="400">
      <map input="100" output="100"/>
      <map input="400" output="400"/>
      <map input="500" output="500"/>
      <map input="600" output="600"/>
      <map input="700" output="700"/>
      <map input="900" output="900"/>
    </axis>
  </axes>
  <sources>
    <source filename="EpsteinSans-Thin.ufo" name="EpsteinSans-Thin" familyname="{FAMILY}" stylename="Thin">
      <location><dimension name="Weight" xvalue="100"/></location>
    </source>
    <source filename="EpsteinSans-Regular.ufo" name="EpsteinSans-Regular" familyname="{FAMILY}" stylename="Regular">
      <location><dimension name="Weight" xvalue="400"/></location>
    </source>
    <source filename="EpsteinSans-Black.ufo" name="EpsteinSans-Black" familyname="{FAMILY}" stylename="Black">
      <location><dimension name="Weight" xvalue="900"/></location>
    </source>
  </sources>
  <instances>
'''
    for weight, (style, ps_style, ps_name) in INSTANCES.items():
        text += f'''    <instance filename="{ps_name}.ufo" name="{FAMILY} {style}" familyname="{FAMILY}" stylename="{style}" postScriptFontName="{ps_name}" styleMapStyleName="{'regular' if weight == 400 else 'bold' if weight == 700 else 'regular'}">
      <location><dimension name="Weight" xvalue="{weight}"/></location>
      <kerning/>
      <info/>
    </instance>
'''
    text += "  </instances>\n</designspace>\n"
    (SOURCE / "EpsteinSans.designspace").write_text(text, encoding="utf-8")


def main():
    base = TTFont(UPSTREAM)
    for weight, (filename, style_name) in MASTERS.items():
        inst = instantiateVariableFont(base, {"wght": weight}, inplace=False, updateFontNames=False)
        ufo = SOURCE / filename
        ttf_to_ufo(inst, ufo, weight, style_name, f"{POSTSCRIPT_PREFIX}-{style_name}")
        print("wrote", ufo)
    write_designspace()
    print("wrote", SOURCE / "EpsteinSans.designspace")


if __name__ == "__main__":
    main()
