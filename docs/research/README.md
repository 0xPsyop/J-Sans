# Research documentation

This directory mirrors the research package that informs Epstein Sans.

## Start here

1. **`validation/FINAL_RESEARCH_ASSESSMENT.md`** — primary source of truth. Consolidates the second-stage validation, confidence tiers 1–5 for all 24 characteristics, the 73-verified spelling inventory, and direct answers to 14 final research questions.
2. **`validation/README.md`** — reading order, structure and reproduction chain.
3. **`validation/reports/`** — nine anonymised domain reports (executive summary, reproduction audit, punctuation, orthography, message structure, spelling deviations, era comparison, thread validation, limitations).
4. **`validation/datasets/`** — six CSV tables (`validated_features`, `punctuation_statistics`, `contraction_statistics`, `spelling_deviations`, `message_structure_statistics`, `era_specific_statistics`).
5. **`validation/analysis/`** — statistical methodology, `validation_metrics.json`, and 13 reproducible analysis scripts.
6. **`initial/`** — **sanitised public versions** of the initial study, preserving aggregates while redacting recipient names, subject examples and corpus fragments (`SANITISATION.md`).
7. **`charts/`** — SVG visualisations generated strictly from the validated datasets by `scripts/generate_research_charts.py`.

## Key corrected numbers used by the implementation

| Finding | Validated value |
|---|---|
| Lowercase message starts | 73.8% vs 12.7%, RR 5.83, AUC 0.81; Yahoo 80.0% → BB 50.0% |
| Lowercase sentence starts | 51.3% vs 9.5% per sentence; 82.1% vs 30.7% message presence |
| Single-sentence messages | 64.0% vs 17.6% (corrected 65.1% vs 20.4%); era-stable |
| Short messages ≤50 chars | 50.6% vs 12.7%; median 49 vs 254 chars; EP shorter in 18/19 matched pairs |
| Greeting absence | 0.5% vs 12.0%; reply-context 0.46% vs 11.9% |
| Strict verbless fragments | 20.1% vs 4.5%, RR 4.47 |
| Double commas | 21.9% vs 3.7%; Yahoo 27.0% → BB 2.2%; 900 runs, 79% exactly two |
| Apostrophe-less contractions | Corrected 11.7% vs 5.5%; Yahoo 6.7% → BB 32.6% |
| Spelling deviations | 73 verified recurring deviations; 378 candidates total |
| Classifier validation | Original held-out AUC 0.9153; grouped thread-aware CV AUC 0.912 ± 0.008 |
| Comma frequency | Demoted: median 0 vs 2; AUC 0.523 (aggregation paradox) |
| Sentence length | Not distinctive: mean 14.6 vs 14.8 tokens |

**Use constraint:** surface-level aggregate consistency only; not authorship identification of any individual communication. Era matching is mandatory for Tier-2 features.
