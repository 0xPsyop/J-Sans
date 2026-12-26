# Family specification

## Naming

| Field | Value |
|---|---|
| Typographic family | Epstein Sans |
| PostScript family prefix | `EpsteinSans` |
| Designer / attribution | Epstein Sans Project (base outlines: Public Sans / Libre Franklin lineage) |
| Version | 1.000 (`head.fontRevision = 1.0`) |
| Licence | SIL Open Font License 1.1 (`fsType = 0`) |
| Vendor ID | `EPBS` |
| Unique ID | `1.000;EPBS;<PostScriptName>` |

## Static instances

| Subfamily | Weight class | Full name | PostScript name | TTF | OTF | WOFF2 |
|---|---:|---|---|---|---|---|
| Regular | 400 | Epstein Sans Regular | `EpsteinSans-Regular` | ✓ | ✓ | ✓ |
| Medium | 500 | Epstein Sans Medium | `EpsteinSans-Medium` | ✓ | ✓ | ✓ |
| Semibold | 600 | Epstein Sans Semibold | `EpsteinSans-Semibold` | ✓ | ✓ | ✓ |
| Bold | 700 | Epstein Sans Bold | `EpsteinSans-Bold` | ✓ | ✓ | ✓ |

Weights are **genuine interpolated instances** of a three-master designspace (Thin 100, Regular 400, Black 900) derived from the Public Sans variable axis. `tests/font/test_font_binaries.py` asserts that `a` outlines differ across all four weights.

## Variable font

`EpsteinSans[wght].ttf` exposes a single `wght` axis (100–900, default 400) with `fvar`, `gvar`, `HVAR`, `STAT` and `avar` tables plus the complete GSUB/GPOS feature set. Shaping with `wght=700` is tested in `tests/opentype/test_shaping.py`.

## Editable source layout

```text
font/source/
├── EpsteinSans.designspace       # 3 masters, 4 instances, wght axis
├── EpsteinSans-Thin.ufo/         # cubic UFO3 outlines, anchors, kerning, features.fea
├── EpsteinSans-Regular.ufo/
├── EpsteinSans-Black.ufo/
└── upstream/                     # PublicSans-wght.ttf + OFL.txt + METADATA.pb
font/features/EpsteinSans.fea     # generated Adobe feature syntax (single source)
```

Build chain: `scripts/generate_rules.py` → `src/opentype/feature_generator.py` → `src/font_builder/ufo_builder.py` → `fontmake` (static TTF/OTF + variable TTF) → metadata & WOFF2 (`scripts/build_font.py`).
