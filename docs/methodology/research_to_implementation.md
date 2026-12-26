# Research → implementation mapping

## Source hierarchy

1. **`docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md`** — primary source of truth. It consolidates the second-stage validation and corrects initial measurement errors.
2. **`docs/research/validation/datasets/*.csv`** — six anonymised aggregate tables consumed directly by `scripts/generate_rules.py` and `scripts/generate_research_charts.py`.
3. **`docs/research/validation/analysis/validation_metrics.json`** — machine-readable headline classifier metrics.
4. **`docs/research/initial/`** — sanitised public versions of the original study, retained for transparency of methodology only. Where initial and validation disagree, **validation wins**.

## Corrections that changed the implementation

| Initial claim | Validated correction | Implementation consequence |
|---|---|---|
| `comma_rate` strong marker (77.9 vs 47.1 / 1k tokens, p≈1e-280) | Aggregation paradox: median 0 vs 2 commas; 57% vs 37% comma-less; AUC 0.523 | **No global comma rule.** Only era-specific doubled delimiters and irregular comma placement |
| `verbless_fragment` 24.5% vs 5.9% | Strict definition 20.1% vs 4.5% (~1/3 initial flags false positives) | Conservative pattern-based fragment option, never random verb deletion |
| `contraction_no_apostrophe` 12.6% vs 7.0% (RR 1.81) | Homograph-corrected 11.7% vs 5.5% (RR 2.13); Yahoo 6.7% → BB 32.6% | Only 9 individually supported forms; `its`/`were`/`cant`/`id`/`ill`/`wont` protected; strict era matching |
| `double_comma` strong general marker | Genuine Yahoo-era habit (27.0% → 2.2%, era RR 0.08) | Restricted to `ss02`/Yahoo; never enabled in BlackBerry |
| `double_period` strong marker | AUC 0.54; length/opportunity effect; 3.6% vs 5.1% in ≤50-char messages | Tier 3 punctuation retained inside composite `ss05`, off by default; the composite itself is the opt-in Epsteinmaxx profile |
| `question_sentence_rate` moderate | Era- and tagline-confounded; late-era EP 0.255 ≈ OC 0.264 | Excluded as an era-independent rule |
| `i_lowercase` moderate | Fails message-level FDR (q=0.071; AUC 0.507) | Excluded from default transformations |
| `sentence_length` 9 vs 10 tokens | Composition artifact; within multi-sentence messages EP marginally longer (11 vs 10), mean 14.6 vs 14.8 | No sentence-shortening rule; structural brevity via fewer sentences and compression |
| 20 verified misspellings | 19 re-verified (`geneve` reclassified as legitimate French spelling) + 54 newly verified = **73**; 249 false positives, 40 insufficient, 11 legitimate, 5 uncertain | Direct CSV import of category 1 only; exclusions enforced in tests |

## Where each finding lives

- **Font (visual GSUB):** lowercase message/sentence openings (`calt`, `ss01`), Yahoo double commas & comma spacing (`ss02`), supported BB contractions (`ss03`), 73 verified spelling deviations (`ss04`), and the complete standalone **Epsteinmaxx composite (`ss05`)**, which also contains the former epsteinmaxx double-period/glued-comma lookups. `ss05` does not need `ss01`–`ss04` enabled alongside it.
- **Companion transformer (actual text):** all of the above plus short-message compression, single-sentence assembly, greeting suppression, verbless fragments, restrained exclamation/ALL-CAPS/please, imperative openings, question-only selection.
- **Documentation only / excluded:** comma frequency, four-plus-dot runs, lowercase standalone `i`, per-sentence question rate, three-dot ellipsis, missing terminal punctuation, sign-offs, sentence length, first-person pronoun density.

## Probability vs. deterministic OpenType

Measured corpus rates are probabilistic; a deterministic font cannot sample them. OpenType uses conservative contextual approximations (e.g. `word, word` → `word,, word`), disclosed in `docs/implementation/opentype_architecture.md`. The companion transformer uses a reproducible seeded PRNG to approximate aggregate rates, verified by `releases/RESEARCH_CONSISTENCY.md`.
