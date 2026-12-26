# Methodology — Statistical and Analytical Specification

## 1. Corpus and measurement layer

- **Input:** `jmail_archive_sent.csv` (14,091 rows; 4,407 body-bearing; 4,386 usable after artifact removal).
- **Attribution (inherited from the original study after review):** message-block level; Epstein = sole-sender rows (name variants), BlackBerry-10 signatures, quote headers carrying his two addresses; correspondents = foreign signatures / foreign-address quote headers; everything undecidable excluded (2,090 blocks). The original parser was re-run and reproduced byte-identically; the v2 feature library (`sv2_common.py`) reproduces every shared original feature count exactly before any extension.
- **Cleaning (inherited plus two corrections found by this stage):** disclaimers, Yahoo taglines (original families), device signatures stripped; this stage additionally removes the surviving `Tired of spam? Yahoo! ...` tagline family and the `Check out ... on Yahoo!` ad family in a *corrected-features* layer (`sv2_tagline_corrected.py`) that reports before/after values rather than silently replacing history.
- **Dedup:** exact fingerprint dedup (original) + near-duplicate analysis (first-60 normalized chars; 59 EP messages in groups) used for distinct-text counts in the spelling inventory and as a robustness variant.

## 2. Units of analysis

- **Primary unit: the message.** Binary features → proportions with Wilson 95% intervals; Fisher exact two-sided; Katz rate-ratio CI; Cohen's *h*; Mann-Whitney U with rank-biserial for continuous features.
- **Token-level rates are reported pooled only for comparability with the original study** and are never used for inference — the original's pooled-token Fisher tests treated ~470k tokens as independent observations; this is the primary statistical defect the validation corrects.
- **AUC:** direction-agnostic univariate receiver-operating characteristic area (max(a, 1−a)) — the practical-distinguishability measure; reported for every feature family member.

## 3. Multiple testing

Benjamini-Hochberg FDR within each family: orthography family (n=9 tests), era family (n=24 tests), spelling/other families as computed. q-values reported alongside raw p-values.

## 4. Thread-aware inference

- **Thread groups:** same-row blocks always grouped; rows merged across exports by (subject stem ≥3 chars, receiver-email stem); empty subjects never merged. 2,727 conversations; 72.5% of EP messages in multi-message threads. The grouping under-groups (conservative for leakage).
- **Cluster bootstrap:** resampling whole conversations with replacement (2,000 draws; numpy-vectorized) for rate CIs and rate differences, including the era difference-in-differences (EP change − OC change, with percentile CI from paired bootstrap draws).

## 5. Discrimination models

- 19-feature logistic regression (identical feature set to the original study), StandardScaler pipeline, C=1.0, max_iter=3000.
- **StratifiedGroupKFold(5, shuffle, seed 13)** grouped by conversation — whole conversations held out. Pooled out-of-fold predictions give accuracy/precision/recall/F1/Brier; calibration slope from logistic recalibration of out-of-fold log-odds.
- Ablations: all features / no length / no punctuation / no orthographic / structure-only; era-stratified (within-Yahoo, within-BlackBerry).
- **Leakage quantification:** random StratifiedKFold(5) CV and the original random 80/20 protocol (seed 13) re-run and compared against grouped CV.

## 6. Manual audits (analyst-in-the-loop, documented)

| audit | sample | verdict encoding |
|---|---|---|
| segmentation accuracy | 40 messages (20 EP, 20 OC, stratified by length) | `reports/message_structure_analysis.md` §2; error classes and directions tallied |
| verbless fragments | 30 EP flagged messages | `work/sv2_inspect_verbless.txt` (local); tallies in `sv2_strict_verbless.json` |
| imperative openings | 30 EP flagged sentences | `work/sv2_inspect_imperative.txt`; strict detector defined from the audit |
| contraction homographs | all 53 ambiguous plain occurrences | `sv2_manual_verdicts.py` (per-message verdicts) |
| spelling candidates | all 378 candidates' contexts | `sv2_spelling_verdicts.py` (5-category classification with rationales) |

Audit dumps live outside the deliverable (corpus text is not shipped); the verdict files carry counts and rationales so every number is reproducible.

## 7. Robustness suite

Six analytic variants (≤20-char exclusion; ≥1,000-char exclusion; single-message threads; undated exclusion; conservative near-duplicate dedupe; segmentation variants B/C) recomputing headline rates and the grouped-CV AUC — `reports/thread_validation_report.md` §4.

## 8. Reproduction chain

```
scripts/sv2_build.py            -> work/sv2_dataset.json (messages + thread ids + features)
scripts/sv2_punct.py             -> work/sv2_punct.json            (Phase 2)
scripts/sv2_structure.py         -> work/sv2_structure.json        (Phase 3)
scripts/sv2_tagline_corrected.py -> work/sv2_tagline_corrected.json
scripts/sv2_spelling.py          -> work/sv2_spelling_raw.json     (Phase 4 evidence)
scripts/sv2_spelling_final.py    -> work/sv2_spelling.json        (Phase 4 inventory)
scripts/sv2_era.py               -> work/sv2_era.json              (Phase 5)
scripts/sv2_validation.py        -> work/sv2_validation.json       (Phase 6)
scripts/sv2_synthesis.py         -> work/sv2_synthesis.json        (Phase 7)
scripts/sv2_datasets.py          -> datasets/*.csv
```
All scripts import `sv2_common.py`; the spelling stage additionally imports the two verdict files. Deterministic seeds throughout (bootstrap 17/11, splits 13, samples 23). Python 3, numpy/scipy/scikit-learn only.
