# Thread Validation Report — Stronger Validation Methodology

---

## 1. Thread-aware grouping (protocol 6.1)

**Construction.** Two levels:
- `thread_row`: all blocks extracted from the same CSV row share an exported thread snapshot — always grouped.
- `thread_conv`: rows additionally merged when they share a normalized subject stem (≥3 chars after stripping Re:/Fwd prefixes and non-alphanumerics) **and** the same receiver-email stem. Empty subjects never merge across rows.

**Structure achieved.** 2,727 conversations containing messages; median thread size 2 messages; p90 = 4; 1,146 single-message threads; **72.5% of EP messages (1,610/2,222) live in multi-message threads** — the correlation problem the protocol flagged is real and large.

**Duplicate handling.** The original's exact-text fingerprint dedup (6,394/15,553 blocks removed) was retained; a near-duplicate layer (first-60-normalized-characters) was added for analysis: 59 EP messages (2.7%) sit in near-duplicate groups — enough to matter at the "2-message recurrence" margin (see the spelling analysis) but immaterial to corpus-level rates.

**Documented limitations.** (a) Same-subject-different-conversation collisions conflate some threads — the grouping only ever *under*-groups, which is conservative for leakage control; (b) conversations with empty subjects cannot be linked; (c) thread identity is metadata-based, not a reply-graph. Under-grouping inflates correlation slightly; the grouped CV below therefore remains mildly optimistic, and the near-zero leakage estimate is an upper bound of honesty, not a lower bound.

## 2. Statistical standards (protocol 6.2)

Applied throughout this package: message-level rates as primary units (never pooled tokens as independent observations — the original's token-level Fisher tests were the largest statistical defect); Wilson 95% intervals; Katz rate-ratio intervals; Cohen's *h*; Mann-Whitney U with rank-biserial; Benjamini-Hochberg FDR across each feature family; thread-aware cluster bootstrap (2,000 resamples of whole conversations) for headline rates and their differences; StratifiedGroupKFold for all cross-validation.

## 3. Held-out discrimination (protocol 6.3)

**Grouped 5-fold CV (whole conversations held out), 19-feature logistic model:**

| model | AUC (mean ± sd) | accuracy | precision | recall | F1 | Brier | calibration slope |
|---|---|---:|---:|---:|---:|---:|---:|
| all 19 features | **0.9123 ± 0.0084** | 0.852 | 0.817 | 0.754 | 0.784 | 0.111 | 0.98 |
| without message length | 0.9023 ± 0.0101 | 0.853 | 0.822 | 0.750 | 0.784 | 0.115 | 0.98 |
| without punctuation features | 0.8958 ± 0.0114 | 0.842 | 0.827 | 0.703 | 0.760 | 0.120 | 0.99 |
| without orthographic features | 0.8739 ± 0.0102 | 0.802 | 0.729 | 0.706 | 0.717 | 0.137 | 0.98 |
| structure features only | 0.8181 ± 0.0104 | 0.765 | 0.689 | 0.619 | 0.652 | 0.163 | 0.99 |

Calibration slopes ≈ 0.98–0.99 across all ablations: the pooled out-of-fold probabilities are well calibrated (slope 1.0 = perfect); Brier 0.11 for the full model on a 35%/65% base-rate problem.

**Comparison with the original study's numbers:**

| quantity | original | this stage |
|---|---:|---:|
| random 80/20 test AUC (protocol reproduced, seed 13) | 0.9153 | 0.9153 (identical) |
| random 5-fold CV AUC | 0.9114 ± 0.0056 | 0.9116 ± 0.0056 |
| **grouped (thread-aware) CV AUC** | not computed | **0.9123 ± 0.0084** |
| without length | 0.9045 | 0.9023 (grouped) |

**Leakage verdict:** the difference between random and grouped CV is −0.0007 — **no material thread-leakage inflation**. The original study's held-out AUC was, on this evidence, honest at the discrimination level. (The original's p-values, by contrast, were optimistic — those did not survive; see `validation_report.md`.) The grouped 0.912 is the defensible operating figure, and 0.9153 remains reproducible under the original protocol.

**Era-stratified (grouped):** Yahoo-era-only 0.932 ± 0.006; BlackBerry-era-only 0.837 ± 0.014.

## 4. Robustness suite (protocol 6.4)

Headline EP/OC rates and grouped-CV AUC under six variants:

| variant | double comma | single-sentence | ≤50-char | verbless | grouped AUC |
|---|---|---|---|---|---:|
| baseline | 21.9% / 3.7% | 64.0% / 17.6% | 50.6% / 12.7% | 24.5% / 5.9% | 0.912 |
| exclude ≤20-char messages | 27.9% / 3.8% | 53.6% / 15.3% | 35.6% / 9.3% | 10.8% / 3.4% | 0.910 |
| exclude ≥1,000-char messages | 21.1% / 3.7% | 66.3% / 20.9% | 52.5% / 15.1% | 25.4% / 7.1% | 0.911 |
| single-message threads only (n=612 EP) | 23.5% / 1.5% | 44.6% / 17.2% | 33.7% / 22.3% | 16.0% / 10.5% | 0.905 |
| exclude undated messages | 21.9% / 3.7% | 64.0% / 17.6% | 50.7% / 12.7% | 24.5% / 5.9% | 0.911 |
| conservative near-duplicate dedup | 21.2% / 3.9% | 64.8% / 19.0% | 51.4% / 14.0% | 24.9% / 6.5% | 0.907 |

**Segmentation variants** (single-sentence rate): A 64.0%/17.6%; B 62.7%/16.9%; C 56.2%/8.7% — contrast robust to (indeed strengthened by) conservative segmentation.

**Findings on sensitivity:**
- The full-model AUC is essentially invariant (0.905–0.912) across every analytic perturbation.
- **Length-anchored features weaken in single-message threads** (≤50-char 33.7% vs 22.3%): one-off thread-starters are longer than his replies within ongoing conversations. The length finding should be stated as "median 49 chars overall" with this qualification, not as an unconditional constant.
- **Verbless fragments are definitionally sensitive to the ≤20-char exclusion** (10.8%) — they live in the shortest messages; the contrast never inverts.
- Sentence-count features are mildly sensitive to segmentation choice; double-comma, greeting and era-stable rates are insensitive to everything tested.
- The most robust single features across all checks: message-length family, single-sentence, greeting absence, lowercase starts (era-matched).

## 5. Summary judgment on the validation methodology

The original study's *statistics* (independence-assuming p-values, pooled-token tests) were its weak layer; its *held-out discrimination* (AUC 0.9153) was, on re-examination under grouped validation, sound. The corrected confidence picture rests on: message-level effect sizes with intervals, FDR control, thread-aware resampling, and the manual measurement audits — all reproducible from `analysis/reproducible_analysis_scripts/`.
