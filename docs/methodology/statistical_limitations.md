# Statistical limitations and ethical boundaries

Condensed from `docs/research/validation/reports/limitations_and_uncertainties.md` and `FINAL_RESEARCH_ASSESSMENT.md`. Read those primary sources for the full accounting.

## What the research measures

Surface-level aggregate consistency of 2,222 conservatively attributed messages (535,975 characters; 92,908 tokens; 2002-12-07 to 2019-07-06) against 4,020 same-archive correspondent messages, with 2,090 ambiguous blocks excluded.

It is **not** authorship identification for any individual document, and it does **not** prove that any generated text is or is not authentic correspondence.

## Attribution and comparison uncertainty

- 2,090 ambiguous blocks (25.1% of attributable+ambiguous material) were excluded; the corpus is a conservative subset.
- The comparison corpus contains an unknowable minority of quoted-back attributed text without re-attributing evidence. Every reported contrast is therefore **conservative** (understated, not overstated).
- The old-era `BlackBerry(R)` signature was ambiguous and not treated as decisive; assistant-drafted messages cannot be detected.
- The baseline is **the correspondent circle**, not English at large. Shared conventions (ellipsis, missing terminal punctuation, sign-off absence, sentence length, first-person density) are correctly classified as non-distinctive against this baseline even if unusual in formal English.

## Measurement and statistical limits

- Verb and imperative detection are lexicon-based; the strict definitions substantially reduce audited false positives but cannot be complete.
- Sentence segmentation is heuristic (audited on 40 messages; three segmentation variants bound the effect).
- Near-duplicate texts (2.7% of messages) are corrected for in spelling distinct-text counts and robustness checks.
- Message-level tests assume independent messages; threads induce residual correlation, bounded by thread-bootstrap CIs and grouped CV (AUC 0.912 ± 0.008 vs original held-out 0.9153; leakage inflation ≈ −0.0007).
- The BlackBerry-era subset is small (458 messages) with wide intervals; era rates also carry account-vs-date definitional slack (32 messages).
- 92,908 tokens is small for fine-grained per-form claims; individual contraction forms and individual spelling tokens are weak evidence — the *inventory as a distribution* is the signal.
- The archive spans 2002–2019 with a 2009–2012 gap (32 messages); no claims cover the gap.

## Scope limits of the implementation

- The visual typeface is an original artistic direction; the corpus does not reveal what typeface the author used.
- Deterministic OpenType rules and the seeded transformer are **artistic approximations** of probabilistic habits, not statistically inferred individual behaviours.
- The experimental combined profile knowingly mixes two eras and is not historically accurate for any single period.
- Synthetic output resembles *aggregate surface statistics* only; it is not a reconstruction of any person's voice, and must not be presented as authentic correspondence.

## Privacy

No raw email archive, parsed message bodies or private intermediate datasets are distributed. Initial research files are sanitised public versions (`docs/research/initial/SANITISATION.md`); validation reports preserve anonymised `R##` recipient labels and contain no message text.
