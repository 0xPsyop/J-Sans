# Validation Report — Second-Stage Stylometric Research

**Project:** independent validation of the initial Epstein-corpus stylometric study
**Date:** 2026-12-26
**Scope:** research-only reanalysis. No text-generation or transformation capability is produced. All findings are surface-consistency descriptors of a conservatively attributed historical corpus; nothing here constitutes proof of authorship of any document.
**Processing:** entirely local. The corpus and its contents were not transmitted to any external service.

---

## 1. What this stage did

The initial study produced a corpus (2,222 conservatively attributed Epstein messages; 4,020 same-archive correspondent messages as the internal comparison baseline; 2,090 ambiguous blocks excluded), a feature set (15 "strong", 2 "moderate", 4 "not distinctive"), 20 verified recurring misspellings, and a held-out logistic model (test AUC 0.9153). This stage independently re-derived every claimable number, challenged the measurement layer with manual audit samples, corrected measurement errors it found, and re-ran the statistical analysis with thread-aware, multiple-testing-controlled methods.

## 2. Reproduction audit — the original research is reproducible

1. **Parser re-run:** the original `parse_corpus.py` re-executed on the raw CSV produced a **byte-identical** block file (MD5 `dd3f257c...` before and after).
2. **Measurement layer:** an independent reimplementation of every shared feature definition reproduced the original published counts exactly — 1,640/509 lowercase message starts, 486/148 double commas, 446/507 double periods, 316/657 three-dot ellipses, 106/292 four-dot runs, 545/238 verbless fragments, 11/483 greetings, 136/78 question-only messages, 7,241/17,846 commas, 1,273/591 spaces-before-comma, 535,975 characters, 95,248 words, 92,908 tokens.
3. **Original validation protocol:** re-running the original random 80/20 split (seed 13) reproduced the published **test AUC 0.9153** exactly.

Consequence: every discrepancy reported below is attributable to **methodology**, not to failure to reproduce the original measurement.

## 3. Methodological review of the original study

Weaknesses found, in order of impact on conclusions:

| # | Issue | Effect on original findings |
|---|---|---|
| 1 | **Surviving Yahoo tagline.** "Tired of spam? Yahoo! Mail has the best spam protection around" escaped the original boilerplate filter in 822/4,020 OC messages (20.4%) and 90/2,222 EP messages (4.1%). It injects 972 spurious OC questions, 971 spurious OC exclamation marks and 2,192 spurious OC "sentences"; 106 EP questions. | question_sentence_rate overstated (RR 0.67 → 0.76 corrected); exclaim direction confirmed but magnitudes revised; single-sentence OC rate revised 17.6% → 20.4% |
| 2 | **Pooled-token p-values.** For comma_rate, space_before_comma, exclaim, allcaps, please, the original ran Fisher tests over all ~470,000 tokens as if independent. | p-values meaningless (p≈1e-280); the honest per-message analysis demotes comma_rate from "strong marker" to a descriptive Tier-3 finding |
| 3 | **Ambiguous contraction homographs.** Plain "ill", "id", "cant", "wont" were counted as apostrophe-less contractions without contextual verification; OC side also carried quoted "Message ID"/"Exim id" header remnants. | after manual classification of all 53 ambiguous occurrences: EP 12.6% → 11.7%, OC 7.0% → 5.5%; the corrected rate ratio strengthens 1.81 → 2.13 |
| 4 | **Verbless-fragment lexicon gaps.** 10 of 30 audited flags were false positives ("told", "waiting", "hope", "taken", "stay", "heard" outside the 70-word lexicon; verbs inside contraction tokens like "Im", "can't reach"). | verbless rate 24.5% → 20.1% (strict definition); contrast survives (RR 4.47) |
| 5 | **Imperative detector false positives.** Interrogatives without "?" ("do you have photos...") and surviving Yahoo ad taglines ("Check out ... on Yahoo!") were counted as imperatives. | imperative rate 6.15% → 4.96% strict; contrast survives (RR 1.72) |
| 6 | **Sentence segmentation artifacts.** Initial-abbreviation over-splitting ("s. gonzales", "ST. James", "U. S"); non-authored remnants inflate OC sentence counts. | biases quantified; headline features robust across three segmentation variants |
| 7 | **Near-duplicate snapshots.** 59 EP messages (2.7%) live in near-duplicate groups; several "recurring in 2 messages" claims collapse to one distinct text. | misspelling recurrence counts corrected (e.g. obvioulsy 4 msgs → 2 distinct texts); the original's two-message threshold was insufficient |
| 8 | **Random-split held-out validation.** Thread-mates could straddle train/test. | quantified: grouped (thread-aware) CV AUC 0.9123 vs random 0.9116/0.9153 — **no material inflation**; the original AUC stands |
| 9 | **Era definition.** Account-based split (1,764/458) vs date-based split (1,734/456 + 32 gap messages) differ by 32 messages. | documented; era conclusions unchanged |
| 10 | **OC contamination by quoted-back Epstein text.** Known in the original; re-confirmed (e.g. OC occurrences of "caribean"/"tomorw" sit in telegraphic quoted fragments). | all contrasts remain conservative (understated) |

## 4. What changed after validation

**Confirmed at full strength (Tier 1):** lowercase message and sentence openings; single-sentence messages; short-message behaviour (≤50 chars); absence of greetings; verbless fragments (corrected definition).

**Confirmed but era-conditional (Tier 2):** double commas (Yahoo era only — collapses 27% → 2.2%); apostrophe-less contractions (rises 6.7% → 32.6%); question-only messages (rises); space-before-comma; reduced please/exclamation/ALL-CAPS usage.

**Demoted (Tier 3/4):** comma_rate (aggregation paradox: the typical Epstein message has *zero* commas — median 0 vs 2 — while his comma-bearing messages are dense; per-message AUC 0.52); i_lowercase (message-level RR 1.17, fails FDR); ellipsis_4plus (AUC 0.51); question_sentence_rate (period-confounded; era-matched contrast disappears); double periods and imperative openings (supported per-sentence but weak discriminators).

**Rejections confirmed (Tier 5):** ellipsis, no-terminal-punctuation, sign-offs, first-person rate, sentence length (the "telegram" is fewer sentences, not shorter ones).

**Net new discoveries:** the two tagline contamination families; the comma aggregation paradox; the sentence-count decomposition (2.22× fewer sentences per message at equal sentence length); the paired-correspondent control (Epstein shorter in 18/19 matched pairs); the difference-in-differences era analysis (exclamation/ellipsis/question declines are largely common period effects); the spelling error-family view; 54 additional verified recurring misspellings beyond the original 20.

## 5. Statistical standards applied in this stage

Message-level proportions with Wilson 95% intervals; Fisher exact two-sided tests; Katz rate-ratio intervals; Cohen's *h* effect sizes; Mann-Whitney U with rank-biserial; Benjamini-Hochberg FDR across feature families; thread-aware cluster bootstrap (2,000 resamples of whole conversations); StratifiedGroupKFold cross-validation; calibration slopes from out-of-fold predictions. Full specification in `analysis/methodology.md`.
