# Validation & Test Report — J Sans v1.100

**Date:** 2026-12-26T16:40:43+00:00
**Platform:** win32, Python 3.12.5

## Validated research headline figures (source: FINAL_RESEARCH_ASSESSMENT.md)

- Original held-out AUC: **0.9153** (reproduced exactly); thread-aware grouped CV AUC: **0.912 ± 0.008** (no material leakage inflation).
- Corpus: 2,222 conservatively attributed messages, 4,020 same-archive correspondents, 2,090 ambiguous blocks excluded.
- Confidence tiers: 6 Tier 1, 7 Tier 2, 4 Tier 3, 2 Tier 4, 5 Tier 5; **73 verified recurring spelling deviations** out of 378 candidates.
- Stable core: lowercase message starts 73.8% vs 12.7%, single-sentence 64.0% vs 17.6%, ≤50 chars 50.6% vs 12.7%, greeting absence 0.5% vs 12.0%, strict verbless fragments 20.1% vs 4.5%.

## Automated suite

```
........................................................................ [ 28%]
........................................................................ [ 56%]
........................................................................ [ 84%]
.........................................                                [100%]
257 passed in 19.01s
```

**Python ↔ browser JS engine parity:**
```
Checked 4728 cases, 0 mismatches.
```

## Test coverage

| Suite | What is verified |
|---|---|
| `tests/font/test_font_binaries.py` | TTF/OTF/WOFF2/variable validity, character coverage (565+ codepoints), kerning GPOS, `mark`/`mkmk` diacritic positioning, vertical metrics consistency, OS/2 weights, name records, fsType 0, distinct weight outlines, editable UFO sources |
| `tests/font/test_installation.py` | Desktop installability; Windows GDI `AddFontResourceExW` + `CreateFontW` + `GetFontData` load check |
| `tests/opentype/test_shaping.py` | HarfBuzz shaping on TTF/OTF/WOFF2/Bold/variable for `calt`, `ss01`–`ss05`; all 66 canonical words / 73 verified deviations; all 9 supported contractions; protected homographs; proper nouns; acronyms; decimals; determinism |
| `tests/opentype/test_ss05_composite.py` | Pre-change individual-feature baselines; standalone `ss05` glyph/position regression against the old full Epsteinmaxx combination on all 13 binaries; disabled-feature no-op checks; no double application when features are combined; complete shared lookup sequence; GSUB lookup/coverage validity; version 1.100 metadata |
| `tests/transformations/test_transformer.py` | 180+ synthetic fixtures across profiles/intensities; protected spans; negation; proper nouns; era divergence; toggles; repeated application; structural scaling; evidence provenance |
| `tests/regression/test_research_consistency.py` | Aggregate movement toward validated distributions, comma median, sentence-length decomposition (see `releases/RESEARCH_CONSISTENCY.md`) |
| `tests/transformations/compare_engines.mjs` | 4,728 cross-engine parity cases between Python and browser JS transformations |

## Browser rendering checks

Chromium (via OpenCode in-app browser):
- All four WOFF2 faces loaded (`document.fonts.check('16px "J Sans"') === true`, 4 faces loaded).
- Live `calt`/`ss01` substitutions confirmed visually in the hero and font playground (`The meeting...` → `the meeting...`, `Please call...` → `please call...`), with original-text reveal restoring plain rendering.
- The Epsteinmaxx font profile is rendered by the real WOFF2 binary with only `ss05` enabled (`calt`, `ss01`–`ss04` all zero); the Transformation Playground remains independent.
- Transformation playground controls (profile switch, intensity, seed, feature toggles, highlighted diff, change log) verified interactively.
- Research charts and tables confirmed to render from `app/data/research_charts.json` and `rules/*.json`.

Specimen screenshots are in `releases/screenshots/`. See `docs/distribution/browser_compatibility.md` for cross-browser and application caveats.

## Binary inventory

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `JSans-Bold.otf` | 82,540 | `a6d105d374be5894…` |
| `JSans-Bold.ttf` | 139,380 | `1d041dcbbd3194e8…` |
| `JSans-Bold.woff2` | 36,336 | `4048c7bf270199a2…` |
| `JSans-Medium.otf` | 83,116 | `26fb2eba1e58d7e8…` |
| `JSans-Medium.ttf` | 138,204 | `bcbd564cad7d0e98…` |
| `JSans-Medium.woff2` | 36,580 | `1bcf8f3d1d5c6fb2…` |
| `JSans-Regular.otf` | 84,124 | `152994169a0d49b6…` |
| `JSans-Regular.ttf` | 138,036 | `cdd919915aeb3d21…` |
| `JSans-Regular.woff2` | 36,848 | `b8eec8f69b1e0c4a…` |
| `JSans-Semibold.otf` | 83,948 | `9e69670eedf6f896…` |
| `JSans-Semibold.ttf` | 138,932 | `ce431d0e7bfa6a6b…` |
| `JSans-Semibold.woff2` | 36,716 | `1791aebc29490ef7…` |
| `JSans[wght].ttf` | 292,452 | `e6c4ada2b780312e…` |

## Known limitations

- OpenType GSUB cannot edit underlying text, randomise substitutions, remember previous messages, inspect wrapped lines, or restructure sentences; these are handled by the local companion transformer.
- GSUB proper-noun protection uses a curated generic list plus structural guards (acronyms, titles, capitalised mid-message words); an unusual proper name at the start of a shaping run can still be lowercased. The transformer uses the same conservative protection and preserves the original text separately for verification.
- The font's deterministic contextual rules are approximations of probabilistic corpus habits (Yahoo double commas 27%, BB contractions 32.6%), not random sampling.
- Browser and office applications differ in how stylistic sets (`ss01`–`ss05`) can be enabled; see `docs/distribution/browser_compatibility.md`.
- Microsoft Word for Windows was located, but it reports an expired licence and refuses automation, so no Word rendering result is claimed. Stylistic Set 5 compatibility requires the manual verification in `docs/distribution/installation.md`; universal application support is not claimed.
