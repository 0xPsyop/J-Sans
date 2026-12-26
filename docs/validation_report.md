# Validation & Test Report — J Sans v1.000

**Date:** 2026-12-26T13:53:02+00:00
**Platform:** win32, Python 3.12.5

## Validated research headline figures (source: FINAL_RESEARCH_ASSESSMENT.md)

- Original held-out AUC: **0.9153** (reproduced exactly); thread-aware grouped CV AUC: **0.912 ± 0.008** (no material leakage inflation).
- Corpus: 2,222 conservatively attributed messages, 4,020 same-archive correspondents, 2,090 ambiguous blocks excluded.
- Confidence tiers: 6 Tier 1, 7 Tier 2, 4 Tier 3, 2 Tier 4, 5 Tier 5; **73 verified recurring spelling deviations** out of 378 candidates.
- Stable core: lowercase message starts 73.8% vs 12.7%, single-sentence 64.0% vs 17.6%, ≤50 chars 50.6% vs 12.7%, greeting absence 0.5% vs 12.0%, strict verbless fragments 20.1% vs 4.5%.

## Automated suite

```
........................................................................ [ 63%]
.........................................                                [100%]
113 passed in 16.54s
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
| `tests/transformations/test_transformer.py` | 180+ synthetic fixtures across profiles/intensities; protected spans; negation; proper nouns; era divergence; toggles; repeated application; structural scaling; evidence provenance |
| `tests/regression/test_research_consistency.py` | Aggregate movement toward validated distributions, comma median, sentence-length decomposition (see `releases/RESEARCH_CONSISTENCY.md`) |
| `tests/transformations/compare_engines.mjs` | 4,728 cross-engine parity cases between Python and browser JS transformations |

## Browser rendering checks

Chromium (via OpenCode in-app browser):
- All four WOFF2 faces loaded (`document.fonts.check('16px "J Sans"') === true`, 4 faces loaded).
- Live `calt`/`ss01` substitutions confirmed visually in the hero and font playground (`The meeting...` → `the meeting...`, `Please call...` → `please call...`), with original-text reveal restoring plain rendering.
- Transformation playground controls (profile switch, intensity, seed, feature toggles, highlighted diff, change log) verified interactively.
- Research charts and tables confirmed to render from `app/data/research_charts.json` and `rules/*.json`.

Specimen screenshots are in `releases/screenshots/`. See `docs/distribution/browser_compatibility.md` for cross-browser and application caveats.

## Binary inventory

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `JSans-Bold.otf` | 82,192 | `ebed814245f48df1…` |
| `JSans-Bold.ttf` | 139,036 | `c2ee3cc51f21156c…` |
| `JSans-Bold.woff2` | 36,508 | `1f63ac1ed23ba682…` |
| `JSans-Medium.otf` | 82,768 | `b5d3831e9f6e4f6c…` |
| `JSans-Medium.ttf` | 137,860 | `0c3c534750083a5a…` |
| `JSans-Medium.woff2` | 36,612 | `c55f507fd8471452…` |
| `JSans-Regular.otf` | 83,776 | `26f11697a8c5694f…` |
| `JSans-Regular.ttf` | 137,692 | `2d8f7e001358ff46…` |
| `JSans-Regular.woff2` | 36,796 | `072a5b51462b6186…` |
| `JSans-Semibold.otf` | 83,600 | `0cd6f7533a5d9bb3…` |
| `JSans-Semibold.ttf` | 138,588 | `3c562eedd6442e5d…` |
| `JSans-Semibold.woff2` | 36,808 | `380f5abd0a5592e3…` |
| `JSans[wght].ttf` | 292,108 | `85f5c01825a2ede5…` |

## Known limitations

- OpenType GSUB cannot edit underlying text, randomise substitutions, remember previous messages, inspect wrapped lines, or restructure sentences; these are handled by the local companion transformer.
- GSUB proper-noun protection uses a curated generic list plus structural guards (acronyms, titles, capitalised mid-message words); an unusual proper name at the start of a shaping run can still be lowercased. The transformer uses the same conservative protection and preserves the original text separately for verification.
- The font's deterministic contextual rules are approximations of probabilistic corpus habits (Yahoo double commas 27%, BB contractions 32.6%), not random sampling.
- Browser and office applications differ in how stylistic sets (`ss01`–`ss05`) can be enabled; see `docs/distribution/browser_compatibility.md`.
