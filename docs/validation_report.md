# Validation & Test Report — Epstein Sans v1.000

**Date:** 2026-12-26T11:53:44+00:00
**Platform:** win32, Python 3.12.5

## Validated research headline figures (source: FINAL_RESEARCH_ASSESSMENT.md)

- Original held-out AUC: **0.9153** (reproduced exactly); thread-aware grouped CV AUC: **0.912 ± 0.008** (no material leakage inflation).
- Corpus: 2,222 conservatively attributed messages, 4,020 same-archive correspondents, 2,090 ambiguous blocks excluded.
- Confidence tiers: 6 Tier 1, 7 Tier 2, 4 Tier 3, 2 Tier 4, 5 Tier 5; **73 verified recurring spelling deviations** out of 378 candidates.
- Stable core: lowercase message starts 73.8% vs 12.7%, single-sentence 64.0% vs 17.6%, ≤50 chars 50.6% vs 12.7%, greeting absence 0.5% vs 12.0%, strict verbless fragments 20.1% vs 4.5%.

## Automated suite

```
........................................................................ [ 67%]
...................................                                      [100%]
107 passed in 15.66s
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
- All four WOFF2 faces loaded (`document.fonts.check('16px "Epstein Sans"') === true`, 4 faces loaded).
- Live `calt`/`ss01` substitutions confirmed visually in the hero and font playground (`The meeting...` → `the meeting...`, `Please call...` → `please call...`), with original-text reveal restoring plain rendering.
- Transformation playground controls (profile switch, intensity, seed, feature toggles, highlighted diff, change log) verified interactively.
- Research charts and tables confirmed to render from `app/data/research_charts.json` and `rules/*.json`.

Specimen screenshots are in `releases/screenshots/`. See `docs/distribution/browser_compatibility.md` for cross-browser and application caveats.

## Binary inventory

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `EpsteinSans-Bold.otf` | 82,228 | `5fd51aae48b962c0…` |
| `EpsteinSans-Bold.ttf` | 139,048 | `d9095b41bb1f38ad…` |
| `EpsteinSans-Bold.woff2` | 36,384 | `41d75544dd1f86a5…` |
| `EpsteinSans-Medium.otf` | 82,804 | `76b52719eea7b061…` |
| `EpsteinSans-Medium.ttf` | 137,872 | `2ea8f3811fd00cd6…` |
| `EpsteinSans-Medium.woff2` | 36,532 | `9464a35f81862d83…` |
| `EpsteinSans-Regular.otf` | 83,812 | `d2b0bf7364bf64c4…` |
| `EpsteinSans-Regular.ttf` | 137,704 | `258d104d1c08cf76…` |
| `EpsteinSans-Regular.woff2` | 36,908 | `64a22cee7adb9242…` |
| `EpsteinSans-Semibold.otf` | 83,636 | `b0b134e45184af28…` |
| `EpsteinSans-Semibold.ttf` | 138,600 | `15701eb978af792a…` |
| `EpsteinSans-Semibold.woff2` | 36,748 | `4f938cf666d5de96…` |
| `EpsteinSans[wght].ttf` | 292,104 | `00f53d9ccf68ba8e…` |

## Known limitations

- OpenType GSUB cannot edit underlying text, randomise substitutions, remember previous messages, inspect wrapped lines, or restructure sentences; these are handled by the local companion transformer.
- GSUB proper-noun protection uses a curated generic list plus structural guards (acronyms, titles, capitalised mid-message words); an unusual proper name at the start of a shaping run can still be lowercased. The transformer uses the same conservative protection and preserves the original text separately for verification.
- The font's deterministic contextual rules are approximations of probabilistic corpus habits (Yahoo double commas 27%, BB contractions 32.6%), not random sampling.
- Browser and office applications differ in how stylistic sets (`ss01`–`ss05`) can be enabled; see `docs/distribution/browser_compatibility.md`.
