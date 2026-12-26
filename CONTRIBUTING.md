# Contributing to J Sans

## Principles

1. **Evidence before rules.** Every transformation rule must trace to a row in `docs/research/validation/datasets/` with its confidence tier, evidence and exceptions recorded in `rules/style_rules.json`. Tier 4/5 findings must never be added as default transformations.
2. **Preserve meaning and privacy.** No rule may invent facts, alter numbers/dates/names/URLs/code, or weaken negation and conditions. Never commit corpus text, recipient names or private intermediate data.
3. **Single source of truth.** `scripts/generate_rules.py` builds `rules/*.json` from the validation CSVs; `src/opentype/rule_index.py` is shared by UFO master generation and feature generation; both the Python and browser JS engines consume the same rules JSON and are cross-checked by `tests/transformations/compare_engines.mjs`.

## Development workflow

```bash
pip install fonttools[woff] fontmake defcon ufoLib2 uharfbuzz pytest brotli matplotlib
python scripts/generate_rules.py
python scripts/build_font.py
python scripts/generate_research_charts.py
node tests/transformations/dump_python.py 2>/dev/null || python tests/transformations/dump_python.py
node tests/transformations/compare_engines.mjs
python scripts/generate_validation_report.py
```

When changing the font's feature syntax: edit `src/opentype/feature_generator.py` (and `rule_index.py` if helper glyphs change), then rebuild — never edit `font/features/JSans.fea` or binaries by hand.

When changing transformation behaviour: update **both** `src/transformation_engine/engine.py` and `app/engine.js`, regenerate `python_outputs.json` via `tests/transformations/dump_python.py`, and confirm 0 mismatches.

## Test suites

- `tests/font/` — FontTools validity, coverage, kerning, mark positioning, naming, distinct weight outlines, Windows GDI installation.
- `tests/opentype/` — HarfBuzz shaping across every TTF/OTF/WOFF2 weight and the variable font for all six features, plus standalone `ss05` composite architecture, pre-change baselines, no-op/double-application checks and GSUB integrity.
- `tests/transformations/` — 180+ synthetic fixtures, protected spans, negation, era divergence, toggles, repeated application, Python↔JS parity.
- `tests/regression/` — aggregate research-consistency checks.

## Licensing of contributions

Contributions are accepted under the SIL Open Font License 1.1 (see `LICENSE`). Do not introduce fonts or code with incompatible licences, and do not use any Reserved Font Name in the J Sans family name.
