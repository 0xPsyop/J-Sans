# Limitations and Uncertainties

Honest accounting of what this validation cannot establish, ordered by impact.

## 1. Attribution uncertainty (inherited, partially quantified)

- 2,090 ambiguous blocks (25% of attributable+ambiguous material) were excluded from all statistics; the corpus is a **conservative subset** of the archive, not the archive.
- The comparison corpus contains an unknowable minority of quoted-back Epstein text with no re-attributing evidence (re-confirmed: OC occurrences of "caribean"/"tomorw" sit in telegraphic quoted fragments). Every EP-vs-OC contrast is therefore **understated**, never overstated, by this contamination.
- The old-era `BlackBerry(R)` signature is genuinely ambiguous; assistant-drafted messages cannot be detected and are attributed to whoever the export says sent them.
- Some OC "sentences" are quoted remnants that survived cleaning even after the two tagline corrections in this stage; the correction removed the quantifiable families (Yahoo spam tagline, ad taglines) but not every quoted line.
- Attribution quality was audited at the *counts* level (byte-identical reproduction) but not by re-labelling a message sample from scratch; the conservative ruleset itself was inherited from the original study after review.

## 2. Measurement limits

- **Verb/imperative detection is lexicon-based.** The strict definitions cut the audited false-positive rates substantially (verbless 10/30 → residual ~2/30; imperative 8/30 → ~1/30) but no closed lexicon is complete; rare verbs can still flip a small number of messages.
- **Sentence segmentation is heuristic.** Audited on 40 messages: EP-side errors roughly offset (3 over-splits vs 3 under-splits); OC-side remnants inflate sentence counts; three segmentation variants bound the effect. Sentence-level features (imperative, per-sentence question rate, sentence length) carry this irreducible uncertainty.
- **Near-duplicates (2.7% of EP messages).** Corrected for in the spelling inventory (distinct-text counts) and in the robustness suite; message-level feature rates shift by ≤0.5pp.
- **Token definition** (letters-only, apostrophe-joinable) excludes digits; phone-number-only messages count as one "token". Consistent with the original study for comparability, but it is a definition, not a truth.
- **The 2,222-message corpus is small in tokens (92,908)** for fine-grained per-form claims (e.g. rare contractions); per-form rates carry wide intervals.

## 3. Statistical limits

- Message-level tests assume messages are the independent unit; threads create residual intra-conversation correlation. Thread-aware bootstrap and grouped CV bound this; **near-duplicates of the same underlying text within threads remain a residual dependence** in descriptive rates.
- BH-FDR was applied within feature families as defined in this package; other groupings would yield slightly different q-values.
- Wilson/Katz intervals are first-order approximations; cluster bootstrap intervals use 2,000 resamples (Monte Carlo error ~0.005 at the 2.5% tail).
- The AUC has its own sampling error (±0.008 across folds); differences smaller than that between variants are not meaningful.
- Era DiD assumes the EP and OC period changes are independent samples; the correspondents' corpus overlaps his conversations (shared period events), which biases DiD toward *under*-detecting Epstein-specific change.

## 4. Era and causal limits

- The two eras confound device with age, period, correspondent mix, and topic mix; no causal attribution to a device is made. The account-based split (1,764/458) and the date-based split (1,734/456/32) differ by 32 messages — era-specific rates carry this definitional slack.
- OC era baselines are date-based while the EP split is account-based; within-era comparisons (e.g. "late-era EP ≈ late-era OC question rate") rest on that alignment.
- The BlackBerry-era corpus is small (458 messages); era-specific rates have wide intervals (e.g. double-comma 2.2% [1.1, 4.0]).

## 5. Corpus-representation limits

- The comparison baseline is **his correspondents**, not English at large: casual-email conventions shared by this circle (no terminal punctuation, ellipsis, sign-off absence, sentence length) are correctly classified as non-distinctive *relative to this baseline*; several would look distinctive against formal English. That is not the comparison this corpus supports.
- Genre/medium confusion: any short casual message from any writer will score somewhat "consistent" with this profile; the model separates Epstein from his correspondents, not informal from formal writing.
- The archive spans 2002–2019 with a 2009–2012 gap (32 messages); no claims cover the gap.
- Date metadata is the export's date rendering; 2 EP and 14 OC messages lack parsed dates.

## 6. Scope limits

- This is **surface-consistency description**, not authorship identification. Nothing here can prove that any disputed document was or was not written by the corpus author; the correct use of these numbers is consistency screening with era-matching, with all caveats above attached.
- Reproducibility: every number in this package is regenerated by the scripts in `analysis/reproducible_analysis_scripts/` against the parsed corpus; the manual audit verdicts (contraction homographs, segmentation samples, verbless and imperative audits, spelling contexts) are analyst judgements encoded in `sv2_manual_verdicts.py` and `sv2_spelling_verdicts.py` with their rationales documented in-file.
- The corpus text itself is not reproduced anywhere in this package (aggregate statistics and token-level error inventories only); no private identifying information beyond anonymized recipient labels is included.
