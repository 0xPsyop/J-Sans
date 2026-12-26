# Executive Summary — Second-Stage Stylometric Validation

**Study design.** Independent re-derivation of every claimable number in the initial stylometric study of the Epstein sent-mail archive: reproduction audit, manual measurement audits, corrected detectors, thread-aware statistics, grouped cross-validation, era difference-in-differences, and a complete re-verification of the spelling-deviation inventory. Research-only: measurement, not generation; surface-consistency description, not authorship identification.

## Headline results

**1. The original research is reproducible.** The parser re-runs byte-identically; an independent reimplementation reproduces every published count exactly; the original validation protocol reproduces its published test AUC (0.9153) exactly.

**2. The held-out discrimination survives stronger validation.** Thread-aware grouped cross-validation gives AUC **0.912 ± 0.008** (vs 0.9153 random-split — leakage inflation ≈ 0). Calibration slope 0.98; Brier 0.11. Without message length: 0.902. Era-stratified: Yahoo-era 0.932, BlackBerry-era 0.837. **The AUC-level claims of the original stand.**

**3. The p-value layer did not survive.** Pooled-token Fisher tests (treating 470k tokens as independent) produced p≈1e-280 class values that vanish under message-level analysis; two "strong" markers (comma_rate, ellipsis_4plus) and one "moderate" (i_lowercase) are demoted; question_sentence_rate is demoted as era- and contamination-confounded.

**4. Two measurement contaminations were found and corrected.** A surviving Yahoo boilerplate tagline ("Tired of spam? Yahoo!...") contaminated 20.4% of the comparison corpus (972 spurious questions, 971 exclamation marks, 2,192 sentences); ambiguous contraction homographs ("ill", "id", "cant", "wont") were misclassified — the corrected contraction contrast *strengthens* (RR 1.81 → 2.13).

**5. Tier classification after validation (24 characteristics):**

| tier | count | contents |
|---|---:|---|
| 1 robust & distinctive | 6 | lowercase message starts; lowercase sentence starts; single-sentence messages; ≤50-char short messages; absence of greetings; verbless fragments (strict definition) |
| 2 supported, context-dependent | 7 | double commas; apostrophe-less contractions; question-only messages; space-before-comma; please; exclamations; ALL-CAPS |
| 3 descriptively interesting | 4 | double periods; comma rate; 4+ dot runs; imperative openings |
| 4 insufficiently supported | 2 | lowercase standalone "i"; per-sentence question rate |
| 5 not distinctive | 5 | ellipsis; no terminal punctuation; sign-offs; sentence length; first-person rate |

**6. The central structural finding is proven, not just repeated.** Median 49 vs 254 characters is a **2.22× difference in sentences per message at equal sentence length** (14.6 vs 14.8 tokens/sentence) — the "telegram" is message assembly, not short sentences. It holds within-correspondent (shorter in 18 of 19 matched pairs), is era-stable, and survives every robustness check.

**7. The era story was refined.** Stable core (short/single-sentence/verbless/greeting-absent) vs Yahoo-era habits that collapse (double commas 27%→2%; double periods 23%→8%) vs BlackBerry-era habits that rise (apostrophe-less contractions 6.7%→32.6%; question-only messages 3.7%→15.5%). Difference-in-differences shows the exclamation/ellipsis/question *declines* are largely common period effects, not Epstein traits.

**8. The spelling inventory grew and hardened.** 19 of the original 20 deviations re-verified (geneve reclassified as French spelling); 73 verified recurring deviations total, organized into error families (caribbean ×11 texts, tomorrow ×10, should ×7 variants); era-persistent; demonstrably typed errors, not OCR/export artifacts; OC "occurrences" are quoted-back contamination.

## What to use and what not to use

For any consistency-diagnostic application: the Tier-1 family across the full span; the Tier-2 family only era-matched; the Tier-4/5 family never. All numbers and caveats in `FINAL_RESEARCH_ASSESSMENT.md`; machine-readable tiers in `datasets/validated_features.csv`.
