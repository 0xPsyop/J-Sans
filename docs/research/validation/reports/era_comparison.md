# Era Comparison — The Two Writing Eras

**Definitions.** Primary split by sending account, matching the original study: jeeproject@yahoo.com (Yahoo webmail, 2002–2008; n=1,764) and jeevacation@gmail.com (BlackBerry 10, 2013–2019; n=458). The difference-in-differences (DiD) control uses date-based eras for both corpora (EP ≤2008: 1,734; EP ≥2013: 456; 32 messages fall in 2009–2012 and are excluded there; OC ≤2008: 3,345; OC ≥2013: 648).

**Interpretation discipline.** Every contrast below is an association. Device/client is one candidate cause among several — others include age, period, correspondent mix and topic mix. The DiD column separates Epstein-specific change from change shared with the correspondents over the same calendar period; causal wording is deliberately avoided throughout.

---

## 1. Full era table (message-level rates; era RR = late/early)

| feature | 2002–08 | 2013–19 | era RR [95% CI] | q(BH) | era verdict |
|---|---:|---:|---|---:|---|
| message starts lowercase | 0.800 | 0.500 | 0.63 [0.57, 0.69] | ~0 | declines, persists |
| sentences start lowercase (any) | 0.881 | 0.590 | 0.67 [0.62, 0.72] | ~0 | declines, persists |
| double comma | 0.270 | 0.022 | **0.08 [0.04, 0.15]** | ~0 | **collapses** |
| double period | 0.231 | 0.083 | 0.36 [0.26, 0.49] | ~0 | collapses |
| apostrophe-less contraction (msg) | 0.024 | 0.090 | 3.67 [2.42, 5.56] | ~0 | **rises ~4×** |
| question-only messages | 0.037 | 0.155 | 4.21 [3.05, 5.80] | ~0 | **rises ~4×** |
| question sentences (any) | 0.141 | 0.255 | 1.82 [1.50, 2.21] | ~0 | rises |
| imperative (any) | 0.181 | 0.087 | 0.48 [0.35, 0.66] | ~0 | halves |
| exclamation (any) | 0.084 | 0.022 | 0.26 [0.14, 0.49] | ~0 | declines |
| ALL-CAPS (any) | 0.058 | 0.083 | 1.42 [0.99, 2.03] | 0.094 | ns |
| please (any) | 0.081 | 0.022 | 0.27 [0.14, 0.51] | ~0 | declines |
| space before comma (any) | 0.210 | 0.118 | 0.56 [0.43, 0.73] | ~0 | declines, persists |
| no terminal punctuation | 0.787 | 0.609 | 0.77 [0.72, 0.84] | ~0 | drift |
| 3-dot ellipsis | 0.152 | 0.105 | 0.69 [0.52, 0.92] | 0.017 | declines |
| 4+ dot runs | 0.053 | 0.028 | 0.54 [0.30, 0.95] | 0.040 | declines |
| **single-sentence messages** | **0.641** | **0.635** | 0.99 [0.92, 1.07] | 0.91 | **stable** |
| **short messages ≤50 chars** | **0.508** | **0.500** | 0.98 [0.89, 1.09] | 0.91 | **stable** |
| **verbless fragments** | **0.240** | **0.264** | 1.10 [0.92, 1.31] | 0.38 | **stable** |
| **lowercase standalone i** | 0.089 | 0.085 | 0.96 [0.68, 1.34] | 0.91 | **stable** |
| **greeting** | 0.005 | 0.004 | 0.86 [0.19, 3.95] | 1.0 | **stable** |
| sign-off | 0.011 | 0.002 | 0.20 [0.03, 1.51] | 0.13 | ns (near-zero both) |
| URL in message | 0.087 | 0.022 | 0.25 | ~0 | composition effect |

## 2. Difference-in-differences — what changed for him vs for everyone

DiD = (EP 2013–19 rate − EP 2002–08 rate) − (OC 2013–19 rate − OC 2002–08 rate); thread-aware cluster bootstrap CI; CI excluding 0 ⇒ Epstein-specific beyond the common period change.

| feature | EP change | OC change | DiD [CI] | reading |
|---|---:|---:|---|---|
| lowercase message start | −0.31 | ~0.01 | **−0.313** [−0.36, −0.27] | EP-specific decline, persists above OC |
| double comma | −0.25 | −0.026 | **−0.222** [−0.27, −0.18] | EP-specific collapse |
| apostrophe-less contraction | +0.066 | +0.003 | **+0.058** | EP-specific rise |
| question-only messages | +0.118 | +0.039 | **+0.079** | EP-specific rise |
| exclamation (any) | −0.062 | −0.371 | **+0.311** | the OC decline is *larger* — period effect dominates |
| 3-dot ellipsis | −0.047 | −0.156 | +0.097 | period effect dominates |
| question sentences (any) | +0.114 | −0.253 | **+0.360** | OC's question style collapsed after 2008; late-era EP ≈ late-era OC |
| please | −0.059 | −0.077 | +0.015 | mostly common decline |
| exclamation/no-terminal | — | — | see table | mixed |

**The era story has three layers:**
1. **Stable core (unchanged across the device switch):** short messages (~50% both eras), single-sentence messages (~64%), verbless fragments (~24–26%), greeting absence (~0.5%), lowercase i. The structural "telegram" identity is era-invariant.
2. **Yahoo-era punctuation habits that collapse:** double commas (27%→2%), double periods (23%→8%), partially space-before-comma (21%→12%), lowercase starts (80%→50%), please. DiD confirms these are Epstein-specific changes.
3. **BlackBerry-era habits that rise:** apostrophe-less contractions (2.4%→9.0% of messages; 6.7%→32.6% of contraction tokens), question-only messages (3.7%→15.5%). Both are EP-specific rises (DiD excludes 0).
4. **Period effects that belong to everyone:** the post-2008 collapse of exclamation marks, ellipses and (in the correspondents) question-heavy style. Attributing these to Epstein would be wrong; the DiD isolates them.

## 3. Era-stratified discrimination

Grouped, thread-aware cross-validation within each era (all 19 features):

| validation set | grouped CV AUC |
|---|---:|
| Yahoo era only (1,764 EP / 3,359 OC) | **0.932 ± 0.006** |
| BlackBerry era only (458 EP / 648 OC) | **0.837 ± 0.014** |
| both eras pooled (2,222 EP / 4,020 OC) | 0.912 ± 0.008 |

Discrimination is stronger within the Yahoo era (richer punctuation cues) and weaker — but still substantial — within the BlackBerry era, consistent with the punctuation-habit collapse leaving mostly structural cues (which remain era-stable).

## 4. Consequences for use

- Era-matching is **mandatory** for the era-dependent family (double commas, double periods, contractions, question-only, lowercase starts, space-before-comma, imperative).
- The era-stable family (message length, single-sentence, verbless, greeting absence, lowercase i) may be applied across the full 2002–2019 span, but with the era-appropriate baseline.
- A document dated 2013–19 written with heavy double commas would be *inconsistent within its era* even though the habit was genuinely Epstein's in 2002–08; the converse applies to apostrophe-less contractions in a 2005 document.
- No causal attribution to the device is made or implied; the DiD analysis separates person-specific from period-wide change without identifying the mechanism.
