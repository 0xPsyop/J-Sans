# Validation protocol

## Reproducibility chain

```bash
python scripts/generate_rules.py             # CSVs -> rules/*.json (asserts 73 verified deviations)
python scripts/build_font.py                 # rules -> FEA -> UFO masters -> fontmake -> metadata/WOFF2
python scripts/generate_research_charts.py   # CSVs + validation_metrics.json -> charts, no invented values
python scripts/sanitize_initial_research.py  # privacy redaction of initial reports
python scripts/generate_validation_report.py # full test suite + engine parity + reports
```

Complete reproduction of the *underlying research* requires the separately held original email archive and parsed intermediate data (see `docs/research/validation/analysis/methodology.md`). The implementation, font and website reproduce fully from the files in this repository.

## Test protocol

1. **Font integrity (`scripts/validate_font.py`, `tests/font/`)** — FontTools parsing of all 13 binaries, coverage of required Unicode ranges, GPOS kern/mark/mkmk, HarfBuzz diacritic positioning, consistent vertical metrics, weight-master distinctness, SFNT naming, `fsType=0`, editable UFO sources, Windows GDI private installation.
2. **Smart-font shaping (`tests/opentype/`)** — HarfBuzz across every TTF/OTF/WOFF2 weight and the variable font: every feature, all 66 canonical words / 73 verified deviations, all 9 supported contractions, protected homographs, proper nouns, acronyms, decimals, determinism, no leaked `.box` glyphs. `tests/opentype/test_ss05_composite.py` also proves each individual feature matches the pre-change output, standalone `ss05` matches the old full Epsteinmaxx combination glyph-for-glyph, disabled features do nothing, manual combinations do not double-apply, and every GSUB lookup reference is valid.
3. **Transformation fixtures (`tests/transformations/test_transformer.py`)** — 180+ synthetic sentences across 17 categories × 4 profiles × 3 intensities; protected spans, negation, proper nouns, era divergence, toggles, repeated application, structural intensity scaling, evidence provenance.
4. **Cross-engine parity (`compare_engines.mjs`)** — 4,728 cases compare browser JS and Python reference outputs byte-for-byte (0 mismatches).
5. **Research consistency (`tests/regression/`)** — aggregate movement toward validated EP distributions on 900 synthetic messages per profile, with explicit disclosure that stylistic similarity ≠ authenticity.
6. **Browser rendering** — Chromium check of all four WOFF2 faces, live `calt`/`ss01` substitutions, playground controls and dataset-driven research charts; documented in `docs/validation_report.md`.

## Release checks before declaring completion

- [x] Build all font binaries from editable UFO source + designspace
- [x] Verify all files with FontTools and HarfBuzz
- [x] Test WOFF2 rendering in Chromium
- [x] Test actual font installation (Windows GDI `AddFontResourceExW`)
- [x] Confirm stylistic sets `ss01`–`ss05` present and active under `latn`, with `ss05` containing the complete standalone composite lookup sequence
- [x] Run all automated tests (see `docs/validation_report.md` for current totals)
- [ ] Manually verify Word for Windows Stylistic Set 5 rendering (Word is present but its licence has expired, blocking automation; guide in `docs/distribution/installation.md`)
- [x] Capture specimen screenshots (see `releases/screenshots/`)
- [x] Document known bugs/limits (`docs/methodology/statistical_limitations.md`, `docs/validation_report.md`)
- [x] Provide installation instructions (`docs/distribution/installation.md`)
- [x] Ensure all source files are in the repository
