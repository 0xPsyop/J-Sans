# Initial Research — Sanitised Public Versions

The four files in this directory are **sanitised public versions** of the initial
stylometric study. They are provided for transparency of methodology, feature
definitions and aggregate statistics only.

## What was removed

- Recipient names and correspondent identifiers (replaced with `[REDACTED]` or the
  anonymised `R##` labels used in the validation package).
- Subject-line examples and corpus text fragments in reports, CSV `example`
  columns, JSON `misspellings[].example` and `subjects.coined_examples_safe`.
- Bigram/trigram and topic-vocabulary lists that could contain short quoted
  fragments or named entities (aggregate counts are retained where reported).
- The original archive filename/path and any recipient identifiers.

## What was preserved

- Corpus counts, date range, attribution and cleaning methodology.
- All 21 statistical feature measurements, tiers, AUCs, p-values and era tables.
- The 103 automated misspelling candidates (token/intended/counts/tier) without
  their illustrative text fragments.
- Held-out validation metrics and caveats.

## Reproducibility note

Complete reproduction of the initial study requires the separately held original
email archive CSV, its parser, and intermediate parsed blocks
(`work/parsed_blocks.json`), none of which are distributed here. The
second-stage validation package in `../validation/` contains only anonymised
aggregate statistics and is reproduced verbatim.

**Primary source of truth for this project:** `../validation/FINAL_RESEARCH_ASSESSMENT.md`.
