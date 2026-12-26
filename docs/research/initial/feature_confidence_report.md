# Feature Confidence Report -- discovered patterns, statistics and confidence

**Method.** Every feature is computed per message (or per token / per
sentence) on both corpora and compared with a two-sided Fisher exact test on
the 2x2 count table, Wilson 95% intervals and a rate ratio. The comparison
baseline is the **same-archive correspondent corpus** (not generic English):
a habit his correspondents share is *not* counted as an Epstein marker, even
when it is unusual relative to formal English.

**Tiers.**
*strong* = p<0.001, rate ratio >= 1.5 or <= 0.67, adequate support;
*moderate* = p<0.05 with a smaller or uncertain effect;
*not_distinctive* = no reliable separation from his own correspondents.
Univariate AUC = held-out discriminability of the single feature.

---

## 1. Strong markers (15)

| Feature | EP k/n | EP rate | OC k/n | OC rate | RR | p | tier | AUC | era 02-08/13-19 | example |
|---|---|---|---|---|---|---|---|---|---| [REDACTED] |
| msg_initial_lowercase | 1640/2222 | **0.738** | 509/4020 | 0.127 | 5.83 | &lt;1e-300 | strong | 0.802 | 0.80 / 0.50 | [REDACTED] |
| sent_initial_lowercase | 3271/6376 | **0.513** | 2433/25635 | 0.095 | 5.41 | &lt;1e-300 | strong | 0.83 |  | [REDACTED] |
| contraction_no_apostrophe | 95/753 | **0.126** | 138/1980 | 0.070 | 1.81 | 5.3e-06 | strong | 0.502 | 0.07 / 0.34 | [REDACTED] |
| double_comma | 486/2222 | **0.219** | 148/4020 | 0.037 | 5.94 | 3.0e-110 | strong | 0.592 | 0.27 / 0.02 | [REDACTED] |
| double_period | 446/2222 | **0.201** | 507/4020 | 0.126 | 1.59 | 1.2e-14 | strong | 0.55 | 0.23 / 0.08 | [REDACTED] |
| ellipsis_4plus | 106/2222 | **0.048** | 292/4020 | 0.073 | 0.66 | 9.5e-05 | strong |  |  | [REDACTED] |
| comma_rate | 7241/92908 | **77.937** | 17846/378590 | 47.138 | 1.65 | 1.9e-280 | strong | 0.532 |  | [REDACTED] |
| space_before_comma_rate | 1273/92908 | **13.702** | 591/378590 | 1.561 | 8.78 | &lt;1e-300 | strong | 0.57 |  | [REDACTED] |
| question_only_message | 136/2222 | **0.061** | 78/4020 | 0.019 | 3.15 | 3.2e-17 | strong | 0.519 | 0.04 / 0.15 | [REDACTED] |
| verbless_fragment | 545/2222 | **0.245** | 238/4020 | 0.059 | 4.14 | 1.0e-95 | strong | 0.59 |  | [REDACTED] |
| imperative_start | 392/6376 | **0.061** | 974/25635 | 0.038 | 1.62 | 2.1e-15 | strong | 0.509 |  | [REDACTED] |
| greeting_start | 11/2222 | **0.005** | 483/4020 | 0.120 | 0.04 | 4.7e-80 | strong | 0.562 | 0.01 / 0.00 | [REDACTED] |
| please_rate | 172/92908 | **1.851** | 1366/378590 | 3.608 | 0.51 | 3.6e-19 | strong | 0.578 |  | [REDACTED] |
| exclaim_rate | 319/92908 | **3.434** | 3921/378590 | 10.357 | 0.33 | 8.6e-110 | strong | 0.635 |  | [REDACTED] |
| allcaps_word_rate | 356/92908 | **3.832** | 8376/378590 | 22.124 | 0.17 | &lt;1e-300 | strong | 0.65 |  | [REDACTED] |

## 2. Moderate markers (2)

| Feature | EP k/n | EP rate | OC k/n | OC rate | RR | p | tier | AUC | era 02-08/13-19 | example |
|---|---|---|---|---|---|---|---|---|---| [REDACTED] |
| i_lowercase | 237/1718 | **0.138** | 635/6558 | 0.097 | 1.42 | 1.8e-06 | moderate | 0.511 | 0.14 / 0.14 | [REDACTED] |
| question_sentence_rate | 485/6376 | **0.076** | 2893/25635 | 0.113 | 0.67 | 9.9e-19 | moderate | 0.643 |  | [REDACTED] |

## 3. NOT distinctive vs. his own correspondents (4)

| Feature | EP k/n | EP rate | OC k/n | OC rate | RR | p | tier | AUC | era 02-08/13-19 | example |
|---|---|---|---|---|---|---|---|---|---| [REDACTED] |
| ellipsis | 316/2222 | **0.142** | 657/4020 | 0.163 | 0.87 | 2.9e-02 | not_distinctive | 0.521 |  | [REDACTED] |
| no_terminal_punct | 1667/2222 | **0.750** | 2861/4020 | 0.712 | 1.05 | 1.1e-03 | not_distinctive |  |  | [REDACTED] |
| signoff_end | 20/2222 | **0.009** | 35/4020 | 0.009 | 1.03 | 8.9e-01 | not_distinctive | 0.5 |  | [REDACTED] |
| first_person_rate | 2510/92908 | **27.016** | 9738/378590 | 25.722 | 1.05 | 2.7e-02 | not_distinctive |  |  | [REDACTED] |

These are the most important honest findings of the study. Ellipsis use,
absence of terminal punctuation, sign-offs, first-person pronoun density and
per-sentence question rate do **not** separate Epstein from the people he
corresponded with -- they are shared conventions of this informal circle
relative to each other. (Several of them would look distinctive against
formal English; that is not the comparison this project makes.)

## 4. Message and sentence structure

| Measure | Epstein | Correspondents |
|---|---|---|
| Median message length | **49 chars** | 254 chars |
| Mean message length | 241.2 | 566.1 |
| Messages <= 50 chars | **50.6%** | 12.7% |
| Messages <= 100 chars | 71.6% | 22.9% |
| Median sentence length | 9 tokens | 10 tokens |
| Single-sentence messages | **64.0%** | 17.6% |

Interpretation: the famous "telegram style" is primarily a property of
**message length and message shape** (median 49 characters, 64.0% single-sentence),
not of sentence length -- his sentences are not shorter than his
correspondents' once a message is underway.

## 5. Recurring misspellings (error profile)

Recurring (>=2 message) spelling deviations, each verified against its corpus
contexts. One-off typos exist in the corpus but are deliberately **not**
treated as markers (no statistical support). The full automated candidate
list (including false candidates such as names and real words) ships in
`discovered_patterns.csv` for transparency.

| Token | Intended | Evidence | Corpus fragment |
|---|---|---|---|
| `wiht` | with | 7 in 7 msgs | [REDACTED] |
| `caribean` | caribbean | 9 in 9 msgs | [REDACTED] |
| `tomorw` | tomorrow (idiosyncratic shortening) | 8 in 8 msgs | [REDACTED] |
| `immediatly` | immediately | 8 in 4 msgs | [REDACTED] |
| `obvioulsy` | obviously | 7 in 4 msgs | [REDACTED] |
| `excercise` | exercise | 6 in 4 msgs | [REDACTED] |
| `availble` | available | 5 in 5 msgs | [REDACTED] |
| `absolutly` | absolutely | 5 in 4 msgs | [REDACTED] |
| `commision` | commission | 5 in 4 msgs | [REDACTED] |
| `threee` | three | 4 in 4 msgs | [REDACTED] |
| `addtion` | addition | 4 in 4 msgs | [REDACTED] |
| `statments` | statements | 3 in 3 msgs | [REDACTED] |
| `attorny` | attorney | 3 in 3 msgs | [REDACTED] |
| `waht` | what | 3 in 3 msgs | [REDACTED] |
| `litle` | little | 3 in 3 msgs | [REDACTED] |
| `geneve` | geneva | 3 in 3 msgs | [REDACTED] |
| `locak` | local | 3 in 3 msgs | [REDACTED] |
| `tomor` | tomorrow | 2 in 2 msgs | [REDACTED] |
| `prostituion` | prostitution | 3 in 3 msgs | [REDACTED] |
| `persoal` | personal | 2 in 2 msgs | [REDACTED] |

## 6. Lexical markers (log-odds vs comparison corpus)

Function-word lifts, normalised per 10,000 tokens (Epstein vs correspondents):
`lets` (2.69 vs 0.18 per 10k), `yes` (7.32 vs 2.51 per 10k), `im` (3.44 vs 1.24 per 10k), `tell` (11.73 vs 5.44 per 10k), `call` (22.6 vs 13.74 per 10k), `come` (10.98 vs 7.71 per 10k), `today` (9.58 vs 7.82 per 10k), `look` (4.63 vs 4.04 per 10k), `see` (16.58 vs 14.84 per 10k), `want` (15.18 vs 14.16 per 10k), `get` (20.24 vs 19.04 per 10k), `tomorrow` (6.35 vs 6.18 per 10k), `ok` (7.1 vs 6.92 per 10k), `id` (0.54 vs 0.53 per 10k), `need` (12.59 vs 13.07 per 10k), `ill` (0.43 vs 0.45 per 10k), `got` (3.44 vs 3.7 per 10k), `know` (16.25 vs 23.75 per 10k)

Elevated bigrams: `a touching` (15), `jury as` (7), `of credibility` (11), `are told` (8), `private banking` (18), `pre trial` (10), `unfair to` (7), `contrast to` (7), `[REDACTED]` (7), `you referred` (7), `full knowledge` (7), `[REDACTED]` (18), `the names` (12), `supreme court` (8), `the fifteen` (8)

Elevated trigrams: `damamge my client` (4), `i responded that` (4), `[REDACTED]` (4), `and the state` (4), `far more than` (6), `the evidence we` (4), `p b reporter's` (4), `understand to be` (6), `office evidence that` (4), `the allegation of` (5)

Topic vocabulary lifts (e.g. legal/markets vocabulary) are computed but
**not recommended for authentication** -- they reflect the archive's subject
matter rather than stable habits. A non-sensitive subset ships in the profile
JSON; the full lists are recomputable with the pipeline.

## 7. Subject-line behaviour (n=2512 outbound rows)

| Pattern | Rate |
|---|---|
| No subject at all | 18.3% |
| Reply w/ inherited subject | 646 rows |
| Self-coined subject in all lowercase | 21.8% of 1406 coined |
| Coined subject contains a question | 1.8% |
| Median coined subject length | 15 chars |
| Link-only outbound messages (no commentary) | 3.5% of pure rows |

Coined subject examples are [REDACTED] in this public version; aggregate subject-line statistics are preserved above.

## 8. Held-out validation

* Logistic model over the 21 message-level features:
  5-fold CV AUC **0.9114 ± 0.0056**, held-out test AUC **0.9153**
  (accuracy 0.8471), on a 4993/1249 train/test split.
* **Without the message-length cue** (the dominant single feature): AUC **0.9045** --
  the fine-grained habits alone still separate held-out messages.
* Strongest single features by univariate AUC: sent_lower_rate (0.83), msg_lower (0.802), log_len (0.791), allcaps_per_tok (0.65), question_rate (0.643), exclaim_per_tok (0.635).

## 9. Era stability (confidence qualification)

1764 messages come from the Yahoo-webmail era (2002-08) and
458 from the BlackBerry era (2013-19). Four headline
features differ sharply between eras and must be era-matched before use:

| Feature | 2002-08 rate | 2013-19 rate | Stable? |
|---|---|---|---|
| msg_lower | 0.8 | 0.5 | **no -- era-dependent** |
| double_comma | 0.27 | 0.022 | **no -- era-dependent** |
| double_period | 0.231 | 0.083 | **no -- era-dependent** |
| contraction_plain | 0.073 | 0.345 | **no -- era-dependent** |
| i_lowercase | 0.136 | 0.145 | yes |
| greeting | 0.005 | 0.004 | yes |
| question_only | 0.037 | 0.155 | **no -- era-dependent** |

Apostrophe-less contractions **rise** (0.073 to 0.345) and double commas
**collapse** (0.27 to 0.022) after the switch of device/client -- consistent
with thumb-typing on a BlackBerry replacing hurried webmail typing.

## 10. False positives, exceptions and interpretation rules

* Every feature is probabilistic. Lowercase message openings occur in
  12.7% of correspondent
  messages; double periods in 12.6%;
  correspondents also write short casual notes.
* Genre/medium confusion: any very short text message, chat or webmail note
  from *any* casual writer will score somewhat "Epstein-like" on this
  profile. The profile separates Epstein from his correspondents, not casual
  English from formal English.
* Era mismatch: a document dated 2019 written with heavy double commas
  (webmail-era habit) would be *inconsistent within its era* even though the
  habit is genuinely Epstein's in the other era. The scorer emits era-aware
  notes for exactly this reason.
* The comparison corpus contains quoted-back Epstein text that could not be
  re-attributed; all contrasts are therefore **underestimated**, never
  overstated, by this contamination.
* ALL-CAPS comparison rate is inflated by header/proper-noun remnants in
  quoted chains; treat that one direction with caution.
* p-values assume message independence; messages in threads are correlated,
  so p-values are optimistic. Rates, rate ratios and CIs are the reliable
  quantities.

## 11. Confidence summary

| Tier | Count | Use in authentication |
|---|---|---|
| strong | 15 | primary evidence, era-matched |
| moderate | 2 | supporting evidence only |
| not_distinctive | 4 | do not cite as markers |
| verified recurring misspellings | 20 | supplementary; individual occurrence is weak evidence, the *inventory* is the signal |
