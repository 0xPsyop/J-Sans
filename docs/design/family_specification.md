# Family specification

## Naming

| Field | Value |
|---|---|
| Typographic family | J Sans |
| PostScript family prefix | `JSans` |
| Designer / attribution | J Sans Project (base outlines: Public Sans / Libre Franklin lineage) |
| Version | 1.000 (`head.fontRevision = 1.0`) |
| Licence | SIL Open Font License 1.1 (`fsType = 0`) |
| Vendor ID | `JSNS` |
| Unique ID | `1.000;JSNS;<PostScriptName>` |

## Static instances

| Subfamily | Weight class | Full name | PostScript name | TTF | OTF | WOFF2 |
|---|---:|---|---|---|---|---|
| Regular | 400 | J Sans Regular | `JSans-Regular` | ✓ | ✓ | ✓ |
| Medium | 500 | J Sans Medium | `JSans-Medium` | ✓ | ✓ | ✓ |
| Semibold | 600 | J Sans Semibold | `JSans-Semibold` | ✓ | ✓ | ✓ |
| Bold | 700 | J Sans Bold | `JSans-Bold` | ✓ | ✓ | ✓ |

Weights are **genuine interpolated instances** of a three-master designspace (Thin 100, Regular 400, Black 900) derived from the Public Sans variable axis. `tests/font/test_font_binaries.py` asserts that `a` outlines differ across all four weights.

## Variable font

`JSans[wght].ttf` exposes a single `wght` axis (100–900, default 400) with `fvar`, `gvar`, `HVAR`, `STAT` and `avar` tables plus the complete GSUB/GPOS feature set. Shaping with `wght=700` is tested in `tests/opentype/test_shaping.py`.

## Editable source layout

```text
font/source/
├── JSans.designspace               # 3 masters, 4 instances, wght axis
├── JSans-Thin.ufo/                 # cubic UFO3 outlines, anchors, kerning, features.fea
├── JSans-Regular.ufo/
├── JSans-Black.ufo/
└── upstream/                       # PublicSans-wght.ttf + OFL.txt + METADATA.pb
font/features/JSans.fea             # generated Adobe feature syntax (single source)
```

The compiled binaries, installed family, and PostScript names are branded J Sans / JSans.

Build chain: `scripts/generate_rules.py` → `src/opentype/feature_generator.py` → `src/font_builder/ufo_builder.py` → `fontmake` (static TTF/OTF + variable TTF) → metadata & WOFF2 (`scripts/build_font.py`).
