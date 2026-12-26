# Changelog

## 1.100 — 2026-12-26

- **OpenType architecture:** `ss05` is now a real, standalone **Epsteinmaxx composite** GSUB feature. Its lookup sequence contains `calt` core openings, `ss01` stable profile, `ss02` Yahoo punctuation, `ss03` BlackBerry contractions, `ss04` verified spelling deviations, and the original epsteinmaxx punctuation. Enabling Stylistic Set 5 alone reproduces the former all-features-on appearance; shared lookups prevent double substitutions.
- **Font Playground:** the Epsteinmaxx preset now enables only `ss05` (with `calt` and `ss01`–`ss04` off) and reports `ss05 — Epsteinmaxx`. Manual toggles remain independent and keep the profile selector synchronised. Specimen and download copy explain the composite.
- **Binaries:** all static TTF/OTF/WOFF2 weights and the variable TTF rebuilt as version 1.100; app font copies, download catalogue and ZIP regenerated from the canonical binaries.
- **Validation:** new FontTools/HarfBuzz regression suite compares pre-change individual-feature output, verifies standalone `ss05` glyph-for-glyph against the old full combination on all 13 binaries, checks no-op disabled features and no double application, and validates GSUB lookup references and version metadata.
- **Desktop documentation:** added Stylistic Set 5 activation guide. Microsoft Word for Windows is present but its expired licence blocks automation, so Word rendering remains awaiting manual verification on a licensed installation; no universal application compatibility is claimed.

## 1.000 — 2026-12-26

- Initial complete release of **J Sans**.
- **Typeface:** editable UFO masters (100/400/900) + designspace; static Regular 400, Medium 500, Semibold 600, Bold 700 in TTF and OTF; browser WOFF2 for all four weights; variable `JSans[wght].ttf` (100–900).
- **Metadata:** SFNT name records, PostScript names, copyright, SIL OFL 1.1 licence, `fsType=0`, kerning (GPOS), `mark`/`mkmk` diacritic positioning, 565+ Unicode codepoints.
- **Base design:** Public Sans (OFL 1.1, no Reserved Font Name), with exact quadratic→cubic degree elevation into UFO cubic masters and directional arrows added; upstream licence and copyright retained.
- **OpenType GSUB:** `calt`, `ss01`–`ss05` implementing lowercase openings, Yahoo double commas/comma spacing, BlackBerry supported apostrophe-less contractions, all 73 verified spelling deviations, and the original punctuation-only `ss05` (expanded into the complete standalone composite in 1.100).
- **Rule database:** generated from six validation CSVs and `validation_metrics.json`; 25 rules with tiers, evidence, exceptions, profiles and explicit exclusions.
- **Companion transformer:** local-only Python and browser JS engines with Mulberry32 deterministic seed, 180+ synthetic fixtures, protected-span/negation guardrails, change log and highlighted diff; 4,728 cross-engine parity cases pass.
- **Showcase website:** hero live typing demo, font playground, transformation playground, full specimen, research charts from validated datasets, 24-feature tier table, 73-deviation inventory, contraction table, about/disclaimer.
- **Validation:** 107 automated tests pass; Windows GDI install check passes; Chromium WOFF2 feature rendering verified; reports in `docs/validation_report.md` and `releases/`.
- **Privacy:** sanitised initial research files; validation package preserved anonymised.
