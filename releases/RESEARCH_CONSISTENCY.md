# Research Consistency Report — Aggregate Synthetic Evaluation

**Date:** 2026-12-26T11:53:44+00:00
**Sample:** 180 synthetic test sentences (`tests/fixtures/sentences.json`) × 5 reproducible seeds = 900 synthetic messages per profile.
**Purpose:** verify that aggregate features of transformed output move toward the validated corpus distributions.

> **Disclosure:** Stylistic similarity is **not** historical authenticity. These numbers measure whether our synthetic transformation engine shifts aggregate surface statistics in the direction documented by `docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md`. They do not establish authorship of any message.

| Aggregate feature | Validated EP | Validated OC | Original fixtures | Core (heavy) | Yahoo (medium) | BlackBerry (medium) | Experimental (heavy) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lowercase message starts | 0.738 (Yahoo 0.800 / BB 0.500) | 0.127 | — | 0.832 | 0.838 | 0.432 | 0.825 |
| Lowercase sentence starts | 0.513 | 0.095 | — | 0.673 | 0.673 | 0.354 | 0.667 |
| Messages ≤50 chars | 0.506 | 0.127 | 0.635 | 0.642 | 0.636 | 0.637 | 0.645 |
| Single-sentence messages | 0.640 | 0.176 | — | 0.872 | 0.872 | 0.870 | 0.874 |
| Greeting presence | 0.005 | 0.120 | — | 0.000 | 0.000 | 0.000 | 0.000 |
| Exclamation presence | 0.072 | 0.373 | — | 0.005 | 0.008 | 0.005 | 0.009 |
| ALL-CAPS presence | 0.064 | 0.351 | — | 0.036 | 0.036 | 0.036 | 0.036 |
| Median commas per message | 0 | 2 | 0 | 0 | 0 | 0 | 0 |
| Double-comma messages | 0.219 (Yahoo 0.270 / BB 0.022) | 0.037 | 0 | 0.000 | 0.082 | 0.000 | 0.108 |
| Space-before-comma messages | 0.191 (Yahoo 0.210 / BB 0.118) | 0.076 | 0 | 0.000 | 0.048 | 0.000 | 0.041 |
| Apostrophe-less contraction rate | 0.117 (Yahoo 0.067 / BB 0.326) | 0.055 | — | 0.190 | 0.190 | 0.295 | 0.248 |
| Mean sentence length (tokens) | 14.6 | 14.8 | 7.468 | 7.381 | 7.425 | 7.346 | 7.400 |

## Interpretation

- All four profiles suppress greetings, exclamations and ALL-CAPS relative to the correspondent baseline, and raise lowercase openings and short/single-sentence message share toward the validated EP values.
- Yahoo applies contextual double commas and space-before-comma; BlackBerry does not, and instead applies supported apostrophe-less contractions more frequently.
- Comma median stays at 0, consistent with the validated aggregation paradox (median 0 vs 2; AUC 0.523). We do **not** globally insert commas.
- The Yahoo double-comma rate on this synthetic fixture set is lower than the corpus's 27%, because the fixtures are dominated by very short messages: in the validated corpus double commas rise from 6.7% in ≤50-char messages to 53.6% in >300-char messages. The deterministic OpenType approximation applies only in eligible `word, word` contexts.
- Mean sentence length is **not deliberately shortened**: transformed means stay within a few percent of the original fixture mean (7.468 tokens). The fixture mix is deliberately short-message-heavy, so its absolute mean cannot be compared directly to the corpus mean of 14.6 tokens; the validated decomposition (2.22× fewer sentences per message, not shorter sentences) is reflected by the increase in single-sentence messages.
- Tier 4/5 findings (lowercase standalone `i`, per-sentence question rate, ellipsis, terminal punctuation, sign-offs, sentence length, first-person density) are deliberately not manipulated.
