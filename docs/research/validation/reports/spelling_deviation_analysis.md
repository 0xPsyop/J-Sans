# Spelling Deviation Analysis — Independent Verification

**Method.** The candidate universe combines (a) the 20 reported deviations, (b) all 103 auto-candidates shipped in the original `discovered_patterns.csv`, and (c) an independent discovery pass (Damerau distance ≤2 with first-letter and frequency constraints against the joint-corpus vocabulary) — 378 unique candidates in total. Every candidate with ≥2 EP messages had all its corpus contexts dumped and inspected by the analyst; each candidate was then assigned to one of five categories. A near-duplicate-aware **distinct-text count** replaces the original's raw message count (59 EP messages, 2.7%, live in near-duplicate groups; a raw "2 messages" can be one text duplicated).

---

## 1. The original 20 re-verified

All 20 re-verify from the corpus with matching raw counts. After near-duplicate collapse and contextual inspection, **19 remain verified recurring deviations**; one is reclassified:

| token | intended | raw | distinct texts | status |
|---|---|---|---:|---|
| wiht | with | 7 in 7 msgs | 7 | verified |
| caribean | caribbean | 9 in 9 | 9 | verified (2 OC occurrences are quoted-back EP-style fragments) |
| tomorw | tomorrow | 8 in 8 | 8 | verified |
| immediatly | immediately | 8 in 4 | 3 | verified |
| obvioulsy | obviously | 7 in 4 | 2 | verified |
| excercise | exercise | 6 in 4 | 3 | verified |
| availble | available | 5 in 5 | 5 | verified |
| absolutly | absolutely | 5 in 4 | 3 | verified |
| commision | commission | 5 in 4 | 3 | verified |
| threee | three | 4 in 4 | 2 | verified |
| addtion | addition | 4 in 4 | 3 | verified |
| statments | statements | 3 in 3 | 2 | verified |
| attorny | attorney | 3 in 3 | 3 | verified |
| waht | what | 3 in 3 | 3 | verified |
| litle | little | 3 in 3 | 2 | verified |
| geneve | Geneva | 3 in 3 | 3 | **reclassified: legitimate/context-dependent** — French spelling of Geneva, used in breakfast-meeting contexts with a French speaker |
| locak | local | 3 in 3 | 2 | verified (2007 and 2019 — spans both eras) |
| tomor | tomorrow | 2 in 2 | 2 | verified (deliberate shortening rather than typo) |
| prostituion | prostitution | 3 in 3 | 3 | verified |
| persoal | personal | 2 in 2 | 2 | verified |

## 2. Classification results (378 candidates)

| category | count | meaning |
|---|---:|---|
| 1 verified recurring deviation | **73** | ≥2 distinct texts, contexts verified, no genuine correspondent-side occurrence |
| 2 possible but insufficiently supported | 40 | raw ≥2 messages collapses to ONE distinct text (near-duplicates), or proper-name variants |
| 3 legitimate / context-dependent | 11 | French spelling (geneve), telegraphic clippings (calif, morn, goin), contractions (cant, youve), export artifacts (couldn, bofc), usage confusion (effecting), real word in context (defiantly) |
| 4 false positive | 249 | legitimate English words or proper nouns flagged by frequency heuristics |
| 5 uncertain | 5 | intended word unclear (docl, pulty, lipd, gtro; phain is likely a name) |

**New verified deviations beyond the original 20 (54 tokens)** include: acording, backround, bettter, businesss, caribeean (a *second* misspelling of caribbean), colums, comission (a second spelling of commission), comparision, consistant, contruction, credibilty, damamge, enought, excercises, finsh, freindship, frineds, garding ("re garding" split), grad ("grad jury"), gret, howeverm, innacurate, interst, investigatin, itpossible ("itpossible to start"), knowldge, mininster, pleae, posesions, posession, previoulsy, previouly, proceding, readilly, repsonse, requirment, ridicoulous, scheudle, shoudl, shoulod, shouold (three *different* misspellings of "should"), simialr, sned, statment, thnaks, thnks, vist, wnat, woud, weill, bellieve, confrim...

## 3. The error-family view (the analytically important reframe)

Recurrence attaches to **intended words**, with variable misspelling realizations. Families by distinct texts:

| intended word | variants | distinct texts | years |
|---|---|---:|---|
| caribbean | caribean, caribeean | **11** | 2005, 2006, 2008, 2013, 2015 |
| tomorrow | tomorw, tomor | **10** | 2013, 2014, 2015, 2019 |
| should | shouold, shoulod, shoudl | 7 | 2006, 2013, 2015 |
| solicitation/prostitution | prostituion, prostittion, solication, solitciation | 6 | 2007, 2008, 2019 |
| statement(s) | statments, statment, stateements | 5 | 2006, 2015, 2016, 2018 |
| exercise | excercise, excercises | 5 | 2005–2007 |
| commission | commision, comission | 5 | 2005, 2006, 2008 |
| previously | previouly, previoulsy | 4 | 2006 |
| possession(s) | posession, posesions | 4 | 2006 |
| friend(ship) | freindship, frineds | 4 | 2006, 2007 |
| grand jury | grad, jurys | 3 | 2006 |
| receiving | receieved, recieving | 2 | 2006, 2007 |

Two distinct error regimes coexist: **stable variants** (wiht ×7, tomorw ×8, caribean ×9 — the same wrong spelling repeatedly) and **word-level error propensity** (solicitation misspelled four different ways across six texts; "should" three ways across seven). Both are characteristic of keyboard typing, not of autocorrect.

## 4. Cross-checks requested by the protocol

- **Correspondent-side occurrence:** only caribean (2) and tomorw (1) appear in OC — all in short telegraphic quoted fragments inside mixed threads, consistent with the documented quoted-back-EP-text contamination. No genuine correspondent shares the error profile.
- **Technical causes:** the deviations are plain ASCII letter sequences — transpositions (wiht, waht, woud), omissions (absolutly, commision), doublings (threee, businesss), splits (garding, itpossible). Export corruption in this archive manifests as header misalignment or mojibake (already filtered); no plausible mechanism converts a correctly typed "with" into "wiht" for two characters. **Not OCR/encoding/export artifacts.**
- **Distribution across time/accounts:** verified deviations span both eras (wiht 2002–2015; caribean 2005–2015; locak 2007 and 2019) — unlike the punctuation habits, the error profile **persists across the device change**, which is evidence that it attaches to the writer rather than the client.
- **One-off mistakes:** deliberately excluded from the verified list (they exist — "plese", "apartmetn", "taekn", "wilth", "confoirmed" appear once) and are reported only as context, never as characteristics.

## 5. Verdict

The original's 20-deviation inventory is confirmed in substance (19/20) with corrected counts. The fuller picture: **73 verified recurring deviations organized into ~50 error families; the inventory as a whole is the signal, not any single token**; the profile is era-persistent and typed, not technical. As in the original study, individual occurrences are weak evidence; the error *distribution* is the supplementary signature.
