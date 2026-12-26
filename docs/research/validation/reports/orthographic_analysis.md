# Orthographic Analysis — Validation of Orthographic Findings

**Scope:** contractions (2.3), the revalidated orthography family (2.6), and the measurement discoveries that revised it. Unit conventions as in `validation_report.md`.

---

## 1. Apostrophe-less contractions (original: 12.6% vs 7.0%)

### 1.1 The measurement problem the original missed

The original counted any plain token matching a contraction key (im, dont, ill, id, cant, wont, ...) as an apostrophe-less contraction. Four of those keys are **legitimate standalone English words**, and the comparison corpus also carries quoted email-header remnants. All 53 ambiguous plain occurrences in both corpora were individually inspected in context:

| form | EP occurrences | genuine contractions | false positives (EP) | OC occurrences | genuine (OC) |
|---|---:|---:|---|---:|---:|
| cant | 3 | 3 ("it cant be jojo", "cant afford air con") | 0 | 0 | 0 |
| ill | 4 | 1 ("ill pay") | 3 adjective ("made me ill", "ill advised", "very ill") | 17 | 6 ("ill call you"...) |
| id | 5 | 0 | 5 noun 'ID' ("name ID" ×4, "a good id") | 20 | 1 ("id do it for less"); 19 noun/header ("Message ID", "Exim id", "tax ID") |
| wont | 0 | 0 | 0 | 4 | 3; 1 adjective "wont to do" |

### 1.2 Corrected results

False-positive occurrences are removed from **both numerator and denominator** (a standalone "ID" is not a contraction token at all):

| measure | EP | OC | RR | p |
|---|---:|---:|---:|---:|
| original definition | 95/753 = 12.6% | 138/1,980 = 7.0% | 1.81 | 5.3e-06 |
| **corrected** | 87/745 = 11.7% | 107/1,949 = 5.5% | **2.13** | 1.1e-07 |

The correction **strengthens** the contrast, because the OC baseline carried three times as many false positives as the EP side (header remnants inside quoted chains). The original finding survives with a larger effect size; the honest estimate is RR 2.13 [1.5, 3.0].

### 1.3 Per-form inventory (selected; full table in `datasets/contraction_statistics.csv`)

| form | EP plain | EP apostrophe'd | EP plain rate | era 02-08 | era 13-19 |
|---|---:|---:|---:|---:|---:|
| im | 32 | 117 | 21.5% | — | high |
| lets | 25 | 23 | 52.1% | — | — |
| thats | 9 | 18 | 33.3% | — | — |
| ill | 4 | 40 | 9.1% (1 genuine) | — | — |
| id | 5 | 17 | 22.7% (0 genuine) | — | — |
| dont | 2 | 146 | 1.4% | — | — |
| cant | 3 | 38 | 7.3% (3 genuine) | — | — |
| ive | 3 | 31 | 8.8% | — | — |

Ambiguous forms (`its`, `were`, `well`) were **never** counted as contractions in either study; for transparency: EP contains 88 "its" vs 74 "it's" and 217 "were" vs 5 "we're" — these possessive/copula forms are legitimate words and are excluded from the contraction rate by design.

### 1.4 Distribution

Per-message-rate analysis (messages containing contractions): EP mean 0.158 vs OC 0.080 (Mann-Whitney p = 4.0e-07; AUC 0.547). By message length: short (≤50 chars) messages are more apostrophe-less (20.0% of their contraction tokens vs 11.2% in longer messages) — the habit lives in quick notes. Era: **6.7% → 32.6%** (corrected; era RR 4.9) — the strongest era *rise* in the feature set; OC is flat (2.3% → 2.6%). Within the BlackBerry era the contrast vs contemporaries is large; within the Yahoo era it is small.

**Verdict.** Tier 2: genuinely supported, materially era-conditional, strengthened by the correction.

## 2. Revalidation of the orthography family

All rates below: EP vs OC message-level, with BH-FDR q-values over the family, Cohen's h, and direction-agnostic univariate AUC (the practical-discriminability measure the original study lacked).

| feature | EP | OC | RR | h | AUC | q(BH) | verdict |
|---|---:|---:|---:|---:|---:|---:|---|
| msg starts lowercase | 73.8% | 12.7% | 5.83 | 1.34 | **0.81** | <1e-30 | confirmed, strongest |
| sentence starts lowercase (presence) | 82.1% | 30.7% | 2.68 | 1.09 | **0.76** | <1e-30 | confirmed |
| standalone lowercase i (presence) | 8.8% | 7.5% | 1.17 | 0.05 | 0.51 | 0.071 | **fails FDR** |
| contraction plain (presence) | 3.8% | 2.5% | 1.50 | 0.07 | 0.51 | 0.007 | weak at message level |
| 4+ dot runs | 4.8% | 7.3% | 0.66 | −0.11 | 0.51 | 1.4e-4 | significant, trivial AUC |
| 3-dot ellipsis | 14.2% | 16.3% | 0.87 | −0.06 | 0.51 | 0.031 | not distinctive |
| exclamation present | 7.2% | 37.3% | 0.19 | −0.77 | 0.65 | ~0 | confirmed (see §3) |
| ALL-CAPS present | 6.4% | 35.1% | 0.18 | −0.76 | 0.64 | ~0 | confirmed with OC-inflation caveat |
| question sentences (presence) | 16.4% | 47.7% | 0.34 | −0.69 | 0.66 | ~0 | **period-confounded** (see §3) |
| no terminal punctuation | 75.0% | 71.2% | 1.05 | 0.09 | 0.52 | 0.0015 | not distinctive |

The table makes the requested distinction explicit: several features have near-zero p-values with AUCs barely above chance (comma-rate family, 4+ dots, no-terminal) — statistical significance without practical distinctiveness. Two original "strong" markers (comma_rate, ellipsis_4plus) and one "moderate" (i_lowercase) move down the confidence ladder on this basis.

## 3. The tagline discovery and its consequences

Manual audit of a 40-message segmentation sample found a Yahoo boilerplate family the original filter missed: **"Tired of spam? Yahoo! Mail has the best spam protection around"** (and wrapped variants) in 822 OC messages (20.4% of the comparison corpus!) and 90 EP messages. A second family, ad taglines ("Check out ... on Yahoo!", "See all the new 2007 cars at Yahoo!"), survives in 8 EP / 13 OC messages.

| feature | original | tagline-corrected |
|---|---:|---:|
| question sentences (per sentence) | EP 7.6% vs OC 11.3% (RR 0.67) | EP 6.2% vs OC 8.2% (RR 0.76) |
| question-only messages | EP 6.1% vs OC 1.9% (RR 3.15) | EP 6.4% vs OC 2.1% (RR 3.07) |
| single-sentence messages | EP 64.0% vs OC 17.6% (RR 3.64) | EP 65.1% vs OC 20.4% (RR 3.19) |
| exclamations per 1,000 tokens | EP 3.43 vs OC 10.36 (RR 0.33) | EP 2.32 vs OC 7.78 (RR 0.30) |
| OC median message length | 254 chars | 234 chars |
| no terminal punctuation | RR 1.05 | RR 1.13 |

Direction of bias: the tagline **inflated OC question, exclamation and sentence counts** — i.e. it overstated the "reduced question/exclamation" contrasts. All headline conclusions survive the correction, with attenuated magnitudes. The exclamation contrast (tier 2) remains large; the per-sentence question contrast shrinks further and, combined with its era confound (§4), is demoted to tier 4.

## 4. Questions: significance vs interpretability

Three different question measurements tell three different stories, and the original reported only the first:
1. **Per-sentence question rate** (original's "moderate", RR 0.67 → corrected 0.76): era-confounded — the OC rate collapsed from 51.7% to 26.4% (any-question messages) between eras while EP rose from 14.1% to 25.5%; difference-in-differences shows the change is dominated by the correspondents' period shift, not by Epstein. Within the 2013–19 window there is **no** question-rate difference between EP and OC.
2. **Question-only messages** (EP 3.15–3.07× higher): genuine and era-rising (3.7% → 15.5%) — a robust tier-2 signature of the BlackBerry era.
3. **Question density per 1,000 tokens** (mean EP 29.95 vs OC 23.93, rank-biserial −0.28): mean and typical disagree because EP's question-only messages are extremely dense while his typical message has no question at all.

The defensible statement: he writes *whole messages that are only questions* at 3× the correspondent rate (rising in the later era), and within-sentence question rates are **not** a stable marker.
