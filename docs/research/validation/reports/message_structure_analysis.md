# Message-Structure Analysis — Validation of Structural Findings

---

## 1. Message length (original: median 49 vs 254 chars)

**Full distributions (characters).**

| statistic | EP | OC |
|---|---:|---:|
| p10 | 11 | 62 |
| p25 | 23 | 116 |
| **median** | **49** | **254** (234 after tagline correction) |
| p75 | 127 | 519 |
| p90 | 297 | 1,101 |
| p95 | 529 | 1,655 |
| p99 | 2,483 | 5,027 |
| mean | 241.2 | 566.1 |
| ≤20 chars | 23.3% | 3.7% |
| ≤50 chars | 50.6% | 12.7% (13.9% corrected) |
| ≤100 chars | 71.6% | 22.9% |
| ≥1,500 chars | 2.8% | 9.2% |
| words: median / mean | 8 / 33.2 | 36 / 103.5 |

**Discriminability.** Length as a single feature: AUC 0.79; Mann-Whitney rank-biserial −0.586. The ≤50-char share: RR 4.0, Cohen's h 0.86. This is the strongest single structural discriminator, as the original said.

**Robustness across analyses.** Median 49 (jeeproject era) vs 50.5 (jeevacation era) — **era-stable**. Excluding ≥1,000-char messages or messages without dates: unchanged. Conservative near-duplicate dedup: unchanged. Paired control below removes the correspondent-composition objection.

**Controlling for correspondence type (paired-correspondent analysis).** For each frequent correspondent with ≥15 messages on both sides, compare the median length of Epstein's messages *to them* against *their* messages (approximated as the row receiver on pure-Epstein rows; mixed-row blocks are excluded because their author cannot be identified):

- 19 matched pairs exist; **Epstein's median is shorter in 18 of 19** (e.g. R02: 36 vs 625; R03: 33 vs 179; R04: 34.5 vs 522; R05: 32 vs 324; R06 — the highest-volume pair and the only non-shorter one —: 179 vs 331.5).
- Short-message behaviour is **not** an artifact of which correspondents dominate the corpus; it holds within individual relationships.

**Concentration.** The ≤50-char share among the top recipients: 60–70% — spread across all frequent correspondents; not a subset behaviour.

**Length–punctuation coupling.** Within EP, message length correlates with comma count (Spearman rho 0.72), with double-comma presence (0.44) and double-period presence (0.50) — the punctuation habits live in the longer messages, quantified in `punctuation_analysis.md`.

**Verdict.** Tier 1: the short-message pattern is statistically robust after thread-aware validation, era-stable, and survives a within-correspondent control.

## 2. Single-sentence messages (original: 64.0% vs 17.6%)

**Three segmentation methods.**

| segmentation | EP single-rate | OC single-rate |
|---|---:|---:|
| A (original: split after .!? + whitespace) | 64.0% | 17.6% |
| B (consume punctuation runs) | 62.7% | 16.9% |
| C (also split at newlines) | 56.2% | 8.7% |

The contrast **widens** under the most conservative segmentation (C), because OC multi-line messages break into more units while EP one-liners do not. Tagline-corrected rates: EP 65.1% vs OC 20.4%.

**Manual segmentation audit (40 messages: 20 EP, 20 OC).**
- EP: 14/20 correctly split; 3 over-split on abbreviations ("s. gonzales", "ST. James", "U. S"); 3 under-split at newlines. The over-splitting bias is *against* the finding (it fragments his messages into more "sentences"); the two errors approximately offset.
- OC: the systematic error is **non-authored remnants** — the surviving Yahoo spam tagline in 9/20 sampled messages, quoted header lines, and initials-as-signature ("EB", "G") counted as sentences. These inflate OC sentence counts (2,192 spurious sentences corpus-wide), *suppressing* the OC single-sentence rate and overstating the contrast. Corrected numbers are reported alongside raw ones.

**Sentence-count distribution.** EP: 1 sentence 64.0%, 2: 15.6%, 3: 6.7%, 4+: 13.8%. OC: 1: 17.6%, 2: 13.3%, 3: 12.8%, 4+: 56.3%. Median chars by sentence count: EP 1-sentence messages median 30 chars, 2-sentence 81, 3-sentence 137.

**Era.** 64.1% (2002–08) vs 63.5% (2013–19): **era-stable** — the most era-robbed structural signature together with message length.

**Verdict.** Tier 1. The measurement is segmentation-robust; the identified biases were all quantified and corrected in the conservative direction.

## 3. Sentence length and the decomposition question (original: median 9 vs 10 tokens)

The research question — is the short writing caused by shorter sentences or by fewer sentences? — is answered decisively by decomposition:

| component | EP | OC | OC/EP ratio |
|---|---:|---:|---:|
| mean characters per message | 241.2 | 566.1 | 2.35 |
| mean sentences per message | 2.87 | 6.38 | **2.22** |
| mean tokens per sentence | 14.57 | 14.77 | **1.01** |

**The entire "telegram" effect is message assembly (2.22× fewer sentences), not sentence length (1.01×)**. Medians (9 vs 10 tokens) reflect message composition, not sentence style: **within multi-sentence messages EP sentences are marginally *longer*** (median 11 vs 10 tokens; rank-biserial +0.05, p = 1.9e-08). Mean tokens/sentence: 14.6 vs 14.8; per-sentence Mann-Whitney rank-biserial −0.029 (p = 0.0004 — significant, trivially). Sentence-length distributions: EP p25/p50/p75/p95 = 4/9/18/36 vs OC 5/10/18/38 tokens. Era: 9.0 median in both eras.

**Verdict.** "Shorter sentences" is **not** a marker (tier 5, as the original's interpretation already hinted; this stage proves it with the decomposition).

## 4. Verbless fragments (original: 24.5% vs 5.9%)

**Measurement audit.** 30 EP messages flagged under the original definition were manually inspected: **10 of 30 were false positives** — the message contains a verb the 70-word lexicon missed ("told", "waiting", "hope/followed", "taken", "stay", "heard") or a verb inside a contraction token ("Im in new york", "ok i'm in", "can't open", "sorry, i can't reach anyone"). The original lexicon-based measure overestimates by roughly one third.

**Corrected strict definition** (extended verb lexicon + contraction tokens counted as verb-bearing + audit-discovered gaps): **EP 20.1% vs OC 4.5%; RR 4.47 [3.8, 5.3]; Cohen's h 0.50; p ≈ 1e-84**. The finding survives the correction with a still-large effect. (Extended-lexicon-only intermediate: 20.7% vs 4.6%.)

**Typology of the 545 original-definition fragments (EP).** noun/adjective phrases 383 (70%), single-word messages 126 (23%) — place names, amounts, phone numbers, one-word answers —, question fragments 31 ("schedule?", "price?"), standalone responses 5. Single-word messages overall: EP 5.76% vs OC 0.67% (RR 8.6).

**Era.** 24.0% → 26.4% (original def) / 20.4% → 22.1% (strict): **era-stable**.

**Sensitivity.** Excluding ≤20-char messages drops the rate to 10.8% (vs OC 3.4%) — by construction the phenomenon lives in the shortest messages; the contrast never collapses.

**Verdict.** Tier 1 under the corrected definition. The caveat from the protocol is respected: not every verb-lexicon-miss message is a deliberate fragment, and the strict definition plus typology separate the genuine fragment classes from parser artifacts.

## 5. Imperative sentence openings (original: 6.1% vs 3.8%)

**Detector corrections.** The original detector (sentence begins with a base-verb from a 38-word list) counts (a) interrogatives that lack a "?" (a do/did-you question ending without a question mark), and (b) surviving Yahoo ad taglines ("Check out ... on Yahoo!"). Manual audit of 30 flagged sentences: **22 genuine imperatives, 8 false positives** (3 ad taglines, 2 questions — 1 without "?", 1 quoted-title fragment, 1 subject-drop borderline, 1 causative borderline).

| detector | EP per-sentence | OC per-sentence | RR |
|---|---:|---:|---:|
| original | 6.15% | 3.80% | 1.62 |
| question-filtered | 5.43% | 3.10% | 1.75 |
| **strict** (questions + interrogative-inversion openers + ad taglines excluded) | **4.96%** | **2.89%** | **1.72** |

**Message level.** Presence: EP 16.2% vs OC 18.8% — **no message-level separation** (more OC sentences per message means more imperative opportunities). Top EP verbs: call (50), do (41), have (35), ask (32), tell (28), get (25), send (17), take (15). Flagged EP imperatives concentrate in short messages: per-sentence rate 14.2% in ≤50-char messages vs 2.7% in >150-char messages. Era: 7.8% → 2.3% per sentence (halves).

**Verdict.** Tier 3: a real per-sentence habit of directive, telegraphic messages — top-heavy in short messages — but not a message-level discriminator.

## 6. Greeting behaviour (original: 0.5% vs 12.0%)

**Presence.** EP 0.50% (11/2,222) vs OC 12.0%; RR 0.041 [0.02, 0.09]; h −0.57.

**Context control — is it a thread artifact?** Restricting to messages whose subject is an inherited Re:/Fwd: thread subject (reply context): EP 0.46% (n=1,755) vs OC 11.9% (n=3,977). In coined/empty-subject messages (new-conversation context or unknown): EP 0.64% vs OC 23.3%. **The contrast persists within each conversational context** — it is not a consequence of replying more and opening threads less. OC greeting inventory: hi 207, dear 131, hey 68, hello 48, greetings 17, good-morning/evening 12.

**Era.** 0.5% vs 0.4% — era-stable.

**Verdict.** Tier 1: the absence of greetings is a stable characteristic, robust to conversational-context controls.

## 7. Remaining structural characteristics

| characteristic | EP | OC | verdict |
|---|---:|---:|---|
| question-only messages | 6.1% | 1.9% (RR 3.15) | tier 2 — era-rising (3.7% → 15.5%) |
| please present | 6.9% | 24.5% (RR 0.28) | tier 2 |
| exclamation present | 7.2% | 37.3% (RR 0.19) | tier 2 — tagline-corrected density 2.32 vs 7.78/1k tokens |
| ALL-CAPS present | 6.4% | 35.1% (RR 0.18) | tier 2 — OC rate inflated by quoted remnants |
| sign-off present | 0.9% | 0.9% | tier 5 — shared absence |
| URL present (pre-removal) | 7.4% | 32.7% | corpus-composition note (quoted web content) |
| no terminal punctuation | 75.0% | 71.2% (RR 1.05; 1.13 corrected) | tier 5 — a convention of the whole circle |

Explicitly distinguishing genuinely distinctive from shared: the distinctive set is message assembly (length, single-sentence, verbless), casing (lowercase starts), and interaction style (no greetings, fewer pleasantries: please/exclaim/allcaps reductions). Shared-convention set: no terminal punctuation, sign-off absence, ellipsis, first-person density, sentence length. Several of the shared set look distinctive against formal English — that is not the comparison this corpus supports.
