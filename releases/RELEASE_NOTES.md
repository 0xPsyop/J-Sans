# Epstein Sans — Release 1.000

**Date:** 2026-12-26 · **Licence:** SIL OFL 1.1

## Contents

- **Installable font binaries:** `font/binaries/EpsteinSans-{Regular,Medium,Semibold,Bold}.{ttf,otf}`, WOFF2 for all four weights, plus `EpsteinSans[wght].ttf` variable.
- **Editable source:** UFO3 masters + designspace + generated Adobe feature syntax (`font/source/`, `font/features/`).
- **Shared rule database:** `rules/*.json` generated from anonymised validation CSVs.
- **Interactive local showcase:** `app/index.html` (serve with `python scripts/serve_app.py`).
- **Research documentation:** sanitised initial study + verbatim anonymised validation package + methodology + design + implementation guides.
- **Validation:** `TEST_REPORT.md`, `RESEARCH_CONSISTENCY.md`, `screenshots/`.

## Headline validation facts encoded

- Original held-out AUC 0.9153 reproduced; thread-aware grouped CV AUC 0.912 ± 0.008.
- 6 Tier 1, 7 Tier 2, 4 Tier 3, 2 Tier 4, 5 Tier 5 characteristics; only Tier 1–2 (plus explicitly opt-in Tier 3) drive transformations.
- 73 verified recurring spelling deviations; 249 false positives, 40 insufficient, 11 legitimate and 5 uncertain candidates excluded.
- Two eras kept distinct: Yahoo 2002–2008 (double commas 27%, lowercase starts 80%, contractions 6.7%) vs BlackBerry 2013–2019 (contractions 32.6%, question-only 15.5%, double commas 2.2%, lowercase starts 50%).

## Known issues / limitations

See `docs/validation_report.md` and `docs/methodology/statistical_limitations.md`. In summary: OpenType cannot edit underlying text or randomise; GSUB proper-noun protection is heuristic; browser and office applications differ in stylistic-set UI; era-specific probabilities are approximated deterministically in GSUB and with a reproducible seed in the companion transformer.

## Installation

See `docs/distribution/installation.md`.
