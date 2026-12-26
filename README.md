# EPSTEIN SANS

**A corpus-derived smart sans-serif typeface and experimental linguistic transformation system.**

Epstein Sans is a complete, installable OpenType sans-serif family (Regular, Medium, Semibold, Bold + variable `wght`) whose OpenType substitutions and companion local text transformer are derived from an independently validated stylometric study of 2,222 conservatively attributed historical emails (2002–2019), compared against 4,020 same-archive correspondent messages.

> **Independent experimental project.** Not affiliated with, endorsed by, or associated with Jeffrey Epstein, his estate, or any related organisation. All output is synthetic. The research describes aggregate surface-level patterns only and does not establish the authorship of any individual message. The typeface design is an original artistic direction; the corpus does not establish what typeface the author used.

---

## Quick start

### Use the font on your computer

Install any of the following from `font/binaries/`:

| Family | TTF | OTF | WOFF2 |
|---|---|---|---|
| Epstein Sans Regular (400) | `EpsteinSans-Regular.ttf` | `EpsteinSans-Regular.otf` | `EpsteinSans-Regular.woff2` |
| Epstein Sans Medium (500) | `EpsteinSans-Medium.ttf` | `EpsteinSans-Medium.otf` | `EpsteinSans-Medium.woff2` |
| Epstein Sans Semibold (600) | `EpsteinSans-Semibold.ttf` | `EpsteinSans-Semibold.otf` | `EpsteinSans-Semibold.woff2` |
| Epstein Sans Bold (700) | `EpsteinSans-Bold.ttf` | `EpsteinSans-Bold.otf` | `EpsteinSans-Bold.woff2` |
| Variable (100–900) | `EpsteinSans[wght].ttf` | — | — |

See `docs/distribution/installation.md` for Windows/macOS/Linux steps and `docs/distribution/browser_compatibility.md` for feature-enablement differences.

### Run the interactive showcase locally

```bash
python scripts/serve_app.py
# open http://127.0.0.1:8765/app/index.html
```

No API key, account, or external model is required. The transformation engine runs entirely in the browser and never uploads your text.

### Build and test from source

```bash
pip install fonttools[woff] fontmake defcon ufoLib2 uharfbuzz pytest brotli
python scripts/build_font.py                 # rules -> features.fea -> UFO -> binaries
python scripts/generate_rules.py             # regenerate rules/*.json from CSVs
python scripts/generate_research_charts.py   # charts from validated datasets
python scripts/validate_font.py              # font + shaping + install tests
python scripts/generate_validation_report.py # full suite + reports
```

---

## What the font does (OpenType GSUB)

| Feature | Behaviour | Evidence |
|---|---|---|
| `calt` | Eligible lowercase message openings (guards proper nouns, acronyms, titles, numbers) | 73.8% vs 12.7%, RR 5.83, AUC 0.81 (Tier 1) |
| `ss01` | Stable corpus orthographic profile: message + lowercase sentence openings | 51.3% vs 9.5% per sentence; 82.1% vs 30.7% presence (Tier 1) |
| `ss02` | Yahoo 2002–2008: contextual double commas and space-before-comma | 27.0% double commas, 21.0% space-before (Tier 2, Yahoo-only) |
| `ss03` | BlackBerry 2013–2019: supported apostrophe-less contractions (`Im`, `lets`, `thats`…); homographs `its`/`were` protected | 32.6% vs 2.6% of contraction tokens (Tier 2, BB-only) |
| `ss04` | 73 category-1 verified recurring spelling deviations imported verbatim from CSV | 73 verified / 378 candidates; era-persistent; typed errors |
| `ss05` | Experimental mid-sentence double periods and comma glued to following word | Tier 3 — opt-in, not a default |

OpenType substitutions are **visual only**: underlying typed text never changes, the font cannot randomise, remember previous messages, inspect wrapped lines, or restructure sentences.

## What the companion transformer does (real text changes)

The local engine (`app/engine.js` and `src/transformation_engine/engine.py`, both driven by `rules/*.json`) produces genuinely rewritten, copyable text:

- **Stable core (Tier 1):** short-message compression (Light/Medium/Heavy), single-sentence assembly, greeting suppression, optional verbless fragments, lowercase openings.
- **Era layers (Tier 2):** Yahoo doubled delimiters & comma spacing; BlackBerry supported apostrophe-less contractions and question-only selection.
- **Restraint:** reduced exclamation marks, ALL-CAPS and generic "please".
- **Guardrails:** preserves URLs, emails, code, numbers, money, dates, proper names, acronyms, negation and conditions; keeps the original text in a separate field; logs every edit with rule ID and validated evidence; reproducible integer seed.

The two eras are deliberately distinct; the **Experimental** profile combines both eras playfully and is not historically accurate for any single period.

---

## Research integrity

The primary source of truth is `docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md`. The second-stage validation corrected several initial measurements:

- **6 Tier 1** robust and distinctive features; **7 Tier 2** context-dependent; **4 Tier 3** descriptively interesting; **2 Tier 4** insufficiently supported; **5 Tier 5** not distinctive.
- **73 verified recurring spelling deviations** across ~50 error families; 249 frequency-based false positives, 40 possible-but-insufficient, 11 legitimate/context-dependent and 5 uncertain entries are **never** implemented.
- **Comma frequency** does not survive proper units of analysis (median 0 commas per EP message vs 2 for correspondents; AUC 0.523) — no global comma-insertion rule exists.
- **Sentence length** is not distinctive (mean 14.6 vs 14.8 tokens); brevity comes from 2.22× fewer sentences per message, not shorter sentences.
- Tier 4/5 findings (lowercase standalone `i`, per-sentence question rate, ellipses, terminal punctuation, sign-offs, first-person density) are excluded from default transformations.

Original held-out AUC 0.9153 reproduced exactly; thread-aware grouped CV AUC 0.912 ± 0.008 (no material leakage inflation).

**Privacy:** no raw email archive, parsed message bodies, or private intermediate data are included. Initial research files are sanitised public versions (`docs/research/initial/SANITISATION.md`); validation reports preserve anonymised `R##` recipient labels.

---

## Repository map

```text
docs/           research (sanitised initial + anonymised validation), design,
                implementation, methodology, distribution, validation report
font/source/    editable UFO masters, designspace, upstream OFL font
font/features/  generated Adobe feature syntax (GSUB)
font/binaries/  TTF, OTF, WOFF2, variable TTF
font/LICENSE    SIL OFL 1.1 (with upstream copyright notice)
rules/          shared, evidence-traceable rule database (JSON)
src/            font_builder, opentype, transformation_engine
app/            browser showcase, JS engine, styles, chart data
tests/          font, opentype, transformations (180+ fixtures), regression
scripts/        reproducible build, rule generation, chart & report scripts
releases/       test report, research consistency report, release notes
```

Full documentation index: `docs/README.md`. Licensing: `docs/distribution/licensing.md`. Known limits: `docs/methodology/statistical_limitations.md`.
