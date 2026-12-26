# Stylometric Validation Package — Second-Stage Research

**Purpose.** Independent validation, challenge and extension of the initial stylometric study of the Epstein sent-mail archive. Research-only: this package measures and reports; it contains no text-generation, transformation or scoring application, and nothing in it identifies the author of any document. All findings are surface-consistency descriptors of a conservatively attributed historical corpus.

**Reading order.**
1. `FINAL_RESEARCH_ASSESSMENT.md` — the consolidated assessment, confidence tiers 1–5 for all 24 characteristics, and direct answers to the 14 final research questions.
2. `reports/executive_summary.md` — one-page overview.
3. `reports/validation_report.md` — reproduction audit and the methodological review of the original study.
4. Domain reports: `reports/punctuation_analysis.md`, `reports/orthographic_analysis.md`, `reports/message_structure_analysis.md`, `reports/spelling_deviation_analysis.md`, `reports/era_comparison.md`, `reports/thread_validation_report.md`.
5. `reports/limitations_and_uncertainties.md` — what this study cannot establish.

**Structure.**
```
stylometric-validation/
├── FINAL_RESEARCH_ASSESSMENT.md
├── reports/            (9 markdown reports)
├── datasets/           (6 CSV: validated_features, punctuation_statistics,
│                        contraction_statistics, spelling_deviations,
│                        message_structure_statistics, era_specific_statistics)
└── analysis/
    ├── methodology.md   (statistical specification)
    ├── validation_metrics.json  (machine-readable headline results)
    └── reproducible_analysis_scripts/  (13 scripts regenerating every number)
```

**Reproduction.** The scripts read `work/parsed_blocks.json` produced by the *original* study's parser (itself re-run and verified byte-identical from `jmail_archive_sent.csv`); run them in order — see the chain at the end of `analysis/methodology.md`. Manual-audit verdicts are encoded in `sv2_manual_verdicts.py` and `sv2_spelling_verdicts.py` with rationales.

**Headline result.** Original parser, measurement layer and held-out AUC reproduce exactly; grouped thread-aware validation confirms the discrimination level (AUC 0.912 ± 0.008); the p-value layer and four feature classifications are corrected; two corpus measurement contaminations are discovered and quantified; the stable structural core (short, single-sentence, verbless, greeting-less, lowercase) is confirmed at full strength with controls; the era story is re-resolved into Epstein-specific vs period-wide changes.

**Privacy note.** No message text is reproduced in this package. Recipients are anonymized to R## labels; quoted fragments are limited to punctuation tokens and ≤5-word detector-error illustrations; aggregate statistics only.
