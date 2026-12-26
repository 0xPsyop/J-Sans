# Changelog

## 1.000 — 2026-12-26

- Initial complete release of **Epstein Sans**.
- **Typeface:** editable UFO masters (100/400/900) + designspace; static Regular 400, Medium 500, Semibold 600, Bold 700 in TTF and OTF; browser WOFF2 for all four weights; variable `EpsteinSans[wght].ttf` (100–900).
- **Metadata:** SFNT name records, PostScript names, copyright, SIL OFL 1.1 licence, `fsType=0`, kerning (GPOS), `mark`/`mkmk` diacritic positioning, 565+ Unicode codepoints.
- **Base design:** Public Sans (OFL 1.1, no Reserved Font Name), with exact quadratic→cubic degree elevation into UFO cubic masters and directional arrows added; upstream licence and copyright retained.
- **OpenType GSUB:** `calt`, `ss01`–`ss05` implementing lowercase openings, Yahoo double commas/comma spacing, BlackBerry supported apostrophe-less contractions, all 73 verified spelling deviations, and experimental double periods/glued commas.
- **Rule database:** generated from six validation CSVs and `validation_metrics.json`; 25 rules with tiers, evidence, exceptions, profiles and explicit exclusions.
- **Companion transformer:** local-only Python and browser JS engines with Mulberry32 deterministic seed, 180+ synthetic fixtures, protected-span/negation guardrails, change log and highlighted diff; 4,728 cross-engine parity cases pass.
- **Showcase website:** hero live typing demo, font playground, transformation playground, full specimen, research charts from validated datasets, 24-feature tier table, 73-deviation inventory, contraction table, about/disclaimer.
- **Validation:** 107 automated tests pass; Windows GDI install check passes; Chromium WOFF2 feature rendering verified; reports in `docs/validation_report.md` and `releases/`.
- **Privacy:** sanitised initial research files; validation package preserved anonymised.
