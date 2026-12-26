# FINAL RESEARCH ASSESSMENT — Validated Stylometric Findings

**Second-stage validation of the initial Epstein-corpus stylometric study.**
**Date:** 2026-12-26. **Status:** research-only. All findings are surface-consistency descriptors of a conservatively attributed historical corpus; none constitute authorship identification. No text-generation or transformation capability is produced by this package.

**Corpus under analysis (unchanged from the original, independently reproduced):** 2,222 conservatively attributed Epstein messages (535,975 characters; 92,908 tokens; 2002-12-07 to 2019-07-06; jeeproject@yahoo.com n=1,764 / jeevacation@gmail.com n=458), 4,020 same-archive correspondent messages as the comparison baseline, 2,090 ambiguous blocks excluded. Parser and measurement layer reproduced byte-identically and count-identically; original held-out protocol reproduced exactly (AUC 0.9153); thread-aware grouped cross-validation gives AUC 0.912 ± 0.008 (no material leakage inflation).

---

## Part I — Confidence tiers (full table)

Machine-readable version with all statistics: `datasets/validated_features.csv`.

### Tier 1 — Robust and distinctive (6)

| feature | EP vs OC | effect | AUC | era | key validation |
|---|---|---|---:|---|---|
| lowercase message starts | 73.8% vs 12.7% | RR 5.83; h 1.34 | 0.81 | declines but persists (0.80→0.50; DiD −0.31) | reproduced exactly; thread-bootstrap CI [0.201,0.235]; stable across all 6 robustness variants |
| lowercase sentence starts | 51.3% vs 9.5% per sentence; 82.1% vs 30.7% of messages | RR 5.41/2.68; h 1.09 | 0.76 | declines but persists | per-sentence and per-message versions agree |
| single-sentence messages | 64.0% vs 17.6% (corrected 65.1% vs 20.4%) | RR 3.19–3.64 | — | **stable** (0.641/0.635) | three segmentation variants: 64.0/17.6, 62.7/16.9, 56.2/8.7 — contrast robust/strengthened; manual segmentation audit performed |
| short messages (≤50 chars) | 50.6% vs 12.7%; median 49 vs 254 chars | RR 4.0; h 0.86 | 0.79 | **stable** (0.508/0.500) | **paired-correspondent control: shorter in 18/19 matched pairs**; full percentile table available |
| greeting absence | 0.5% vs 12.0% | RR 0.041; h −0.57 | 0.56 | **stable** | reply-context control: 0.46% vs 11.9% inside reply-context messages — not a thread artifact |
| verbless fragments (strict definition) | 20.1% vs 4.5% | RR 4.47; h 0.50 | — | **stable** (0.204/0.221) | manual audit: original lexicon definition overestimates by ~1/3; typology: 70% noun/adjective phrases, 23% single words |

### Tier 2 — Supported but context-dependent (7)

| feature | EP vs OC | effect | era behaviour |
|---|---|---|---|
| double commas | 21.9% vs 3.7% | RR 5.94; h 0.59; AUC 0.59 | **Yahoo-era only**: 27% → 2.2% (era RR 0.08); 900 runs, 79% exactly-two, 67% in word,,word replacement position; spread across recipients (top correspondent = 10% of double-comma messages at 4.2% of messages) |
| apostrophe-less contractions (corrected) | 11.7% vs 5.5% | RR 2.13 (up from 1.81 after homograph correction) | **rises**: 6.7% → 32.6% of contraction tokens (era RR 4.9); OC flat; DiD +0.058 EP-specific |
| question-only messages | 6.1% vs 1.9% | RR 3.07 (tagline-corrected) | **rises**: 3.7% → 15.5% |
| space before comma | 19.1% vs 7.6% of messages; 13.7 vs 1.56 per 1k tokens | RR 2.5; AUC 0.56 | declines but persists: 21% → 11.8% |
| please present | 6.9% vs 24.5% | RR 0.28 | declines 8.1% → 2.2% (partly period) |
| exclamation present | 7.2% vs 37.3% | RR 0.19; h −0.77; AUC 0.65 | both eras decline (period-heavy); corrected density 2.32 vs 7.78 per 1k tokens |
| ALL-CAPS present | 6.4% vs 35.1% | RR 0.18; h −0.76; AUC 0.64 | OC early-era rate inflated by quoted remnants |

### Tier 3 — Descriptively interesting (4)

| feature | EP vs OC | why not higher |
|---|---|---|
| double periods | 20.1% vs 12.6% (RR 1.59; h 0.20) | AUC 0.54; ≤50-char messages show **no** difference (3.6% vs 5.1%); difference is an opportunity effect in longer messages; era-limited |
| comma rate | pooled 77.9 vs 47.1 per 1k tokens | **aggregation paradox**: typical EP message has **zero** commas (median 0 vs 2; 57% vs 37% comma-less); per-message density AUC 0.523, rank-biserial −0.046 — not a discriminator |
| 4+ dot runs | 4.8% vs 7.3% (q 1.4e-4) | AUC 0.51; OC rate inflated by quoted-article remnants; period effect dominates |
| imperative openings | 4.96% vs 2.89% per sentence (strict; RR 1.72) | message-level presence 16.2% vs 18.8% — **no** message-level separation; concentrated in short messages; era-limited (halves) |

### Tier 4 — Insufficiently supported (2)

| feature | finding |
|---|---|
| lowercase standalone "i" | message-level presence 8.8% vs 7.5%; RR 1.17; **q_BH 0.071 (fails FDR)**; AUC 0.507 — the token-level RR 1.42 rested on pooled counts |
| per-sentence question rate | corrected 6.2% vs 8.2% (RR 0.76) but era-confounded: OC any-question rate collapsed 51.7% → 26.4% after 2008 while EP rose 14.1% → 25.5%; **late-era EP ≈ late-era OC (0.255 vs 0.264)**; DiD +0.36 dominated by OC's change |

### Tier 5 — Not distinctive (5)

Three-dot ellipsis (14.2% vs 16.3%); no terminal punctuation (75.0% vs 71.2%; corrected RR 1.13); sign-offs (0.9% vs 0.9%); **sentence length** (median 9 vs 10 tokens — a composition artifact: within multi-sentence messages EP sentences are marginally *longer*, median 11 vs 10); first-person rate (RR 1.05). These are conventions of the whole correspondence circle.

### Supplementary strand — recurring spelling deviations

19 of the original 20 re-verified (geneve reclassified as legitimate French spelling of Geneva); **73 verified recurring deviations** total after independent discovery and near-duplicate-aware recount; organized as error families (caribbean ×11 distinct texts across 2005–2015; tomorrow ×10; should ×3 variants ×7 texts; solicitation/prostitution 4 variants ×6 texts); typed errors (transpositions/omissions/doublings), not OCR/export artifacts; era-persistent; OC occurrences shown to be quoted-back contamination. Individual tokens are weak evidence; the inventory as a distribution is the signal.

---

## Part II — Answers to the final research questions

**1. Which original punctuation findings survive stronger validation?**
Space-before-comma survives cleanly (RR 2.5 message-level, era-qualified). Double commas survive as a genuine Yahoo-era habit with full positional characterization. Double periods survive statistically but as a weak discriminator (AUC 0.54) whose difference is substantially a length/opportunity effect. Comma *frequency* does not survive proper units of analysis.

**2. Are double commas, double periods and unusual comma placement genuinely recurring?**
Double commas: yes — 900 runs, 79% exactly-two attached to the preceding word, 67% in the exact `word,, word` replacement position of a conventional comma, spread across recipients and stable 22–30% within 2005–2008, collapsing after the era change. Unusual comma placement: yes — space-before (2.5×) and glued-after (19% vs 10.5% of commas) are real placement habits. Double periods: real but weak (mostly mid-sentence pauses co-occurring with double commas, phi 0.29); as a marker it is tier 3.

**3. Are apostrophe-less contractions sufficiently supported across individual words and both eras?**
As a family: yes (corrected RR 2.13, strengthened by the homograph correction; OC contamination direction verified). Across eras: the effect *inverts in location* — small in the Yahoo era (6.7% vs 2.3%), large in the BlackBerry era (32.6% vs 2.6%). Per-word support is thin for all but the most frequent forms (im, lets, thats); era-matching is mandatory.

**4. Is the short-message pattern robust after controlling for threads and context?**
Yes, on three independent grounds: thread-aware grouped CV (AUC unchanged); conservative dedupe and metadata filters (rates unchanged to 0.5pp); and the **paired-correspondent control — shorter than the same correspondent's messages in 18 of 19 matched pairs**. Qualification: in single-message threads (thread openers) his messages run longer (≤50-char share 33.7% vs 22.3% OC).

**5. Is the single-sentence rate reliable?**
Yes: 64.0% vs 17.6%, tagline-corrected 65.1% vs 20.4%, robust across three segmentation variants, era-stable (0.641/0.635), with audited error bounds on both sides.

**6. Are verbless fragments and imperative openings genuinely distinctive?**
Verbless fragments: yes under the strict definition (20.1% vs 4.5%, RR 4.47) — with the honest caveat that the original definition overestimated by ~1/3 and the phenomenon lives in the shortest messages. Imperative openings: a real per-sentence habit (4.96% vs 2.89% strict) that does **not** separate messages (presence 16.2% vs 18.8%) — tier 3, not the "strong marker" of the original.

**7. Is the absence of greetings stable?**
Yes: 0.5% vs 12.0% overall, 0.46% vs 11.9% *within reply-context messages*, era-stable — the strongest conversational signature in the corpus.

**8. Which recurring spelling deviations are independently verified?**
19/20 originals (with corrected distinct-text counts: obvioulsy 2 distinct texts, threee 2, immediatly 3, commision 3, litle 2, statments 2, locak 2); plus 54 newly verified tokens; 40 demoted to "possible but insufficient" (single-distinct-text after near-duplicate collapse); 249 frequency-heuristic false positives; 11 legitimate/context-dependent (incl. geneve); 5 uncertain.

**9. Yahoo-era-specific characteristics:** double commas, double periods, space-before-comma (partial), lowercase starts (partial — persist reduced), please, imperative openings, links-in-message (composition).

**10. BlackBerry-era-specific characteristics:** apostrophe-less contractions (strong rise), question-only messages (strong rise), question sentences any (rise), no-terminal-punctuation drift.

**11. Characteristics stable across both eras:** short messages, single-sentence messages, verbless fragments, greeting absence, lowercase "i", sign-off absence, sentence length, the spelling-error profile. **The stable core is the corpus's identity; the era families are its context.**

**12. Which original results were overstated or methodologically weak?**
(i) comma_rate — pooled-token p-value (≈1e-280) invalid; message-level reality inverts the story (median zero commas); (ii) ellipsis_4plus — significant but trivial (AUC 0.51) and period-inflated; (iii) i_lowercase — fails message-level FDR; (iv) question_sentence_rate — era- and tagline-confounded, disappearing in the late era; (v) imperative_start — detector false positives (questions, ad taglines); (vi) verbless_fragment — lexicon false positives (~1/3); (vii) contraction rate — homograph misclassification (direction of net bias: understated the contrast); (viii) held-out AUC — *not* overstated (leakage ≈ 0).

**13. Which findings have strong significance but limited practical distinctiveness?**
Comma rate (p≈1e-280-class originally; AUC 0.523). Four-plus-dot runs (q 1.4e-4; AUC 0.512). No-terminal-punctuation (p 0.0015; AUC 0.519). Three-dot ellipsis (p 0.031; AUC 0.511). Lowercase "i" at token level (p 1.8e-6 originally; message-level AUC 0.507). Statistical significance without an effect size worth using is the signature of these five.

**14. Most defensible overall description of the corpus's linguistic and orthographic characteristics:**

> The attributed corpus is characterized by **message-level telegraphic assembly**: about half of the messages are ≤50 characters, 64% consist of a single sentence, and a fifth are verbless fragments (noun phrases, single words, answers), produced with a strong preference for lowercase message and sentence openings and without greetings or pleasantry markers (please, exclamation marks, ALL-CAPS words all markedly reduced vs the same-archive correspondents). Sentence length itself is normal (≈14.6 tokens mean) — the brevity is achieved by writing fewer sentences, not shorter ones. Superimposed on this stable core are two era-specific layers: a Yahoo-webmail-era doubled-delimiter typing habit (double commas 27%, double periods 23%, spacing irregularity around commas) that disappears after 2008, and a BlackBerry-era layer of apostrophe-less contractions (rising to ~33% of contraction tokens) and pure-question messages (rising to 15.5%). A persistent spelling-error inventory (≥73 recurring deviations concentrated in ~50 word families, e.g. caribbean, tomorrow, should, solicitation) spans both eras and is inconsistent with OCR or export artifacts. Against the same-archive correspondent baseline, the non-distinctive properties are: sentence length, ellipsis use, terminal punctuation omission, sign-offs, and first-person density — shared conventions of this correspondence circle.

**Supporting evidence index:** `reports/` (nine analyses), `datasets/` (six tables), `analysis/validation_metrics.json` (machine-readable), `analysis/methodology.md` (statistical specification), `analysis/reproducible_analysis_scripts/` (regeneration code).

**Use constraints:** era-matching mandatory for the tier-2 family; tier-4/5 findings must not be cited as markers; all contrasts are conservative (contaminated-in-EP's-favour baseline); the description is of surface consistency only — none of it identifies the author of any document.
