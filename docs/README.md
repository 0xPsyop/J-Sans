# Documentation index

## Research

| Path | Contents |
|---|---|
| `research/validation/FINAL_RESEARCH_ASSESSMENT.md` | **Primary source of truth** — consolidated validated findings, tiers 1–5, answers to 14 research questions |
| `research/validation/README.md` | Reading order and reproduction chain |
| `research/validation/reports/` | Nine anonymised second-stage validation analyses |
| `research/validation/datasets/` | Six validated CSV tables |
| `research/validation/analysis/methodology.md` | Statistical specification |
| `research/validation/analysis/validation_metrics.json` | Machine-readable headline results |
| `research/validation/analysis/reproducible_analysis_scripts/` | 13 scripts regenerating every validated number (require separately held parsed corpus) |
| `research/initial/` | **Sanitised public versions** of the original study; see `SANITISATION.md` |
| `research/charts/` | SVG charts generated strictly from the validated datasets |

## Design

| Path | Contents |
|---|---|
| `design/typeface_design_rationale.md` | Visual identity, base font licence audit, design decisions |
| `design/glyph_coverage.md` | Unicode coverage, diacritics, symbols, metrics |
| `design/family_specification.md` | Weights, masters, naming, vertical metrics, file formats |

## Implementation

| Path | Contents |
|---|---|
| `implementation/opentype_architecture.md` | GSUB/GPOS structure, helper glyphs, lookup ordering, technical limits |
| `implementation/style_rule_mapping.md` | Every rule mapped to validated evidence and exceptions |
| `implementation/text_transformation_engine.md` | Transformer architecture, protected spans, intensity, determinism |
| `implementation/feature_reference.md` | Feature tags and controls in fonts and browser |

## Methodology

| Path | Contents |
|---|---|
| `methodology/research_to_implementation.md` | How validated findings become rules (and what is intentionally excluded) |
| `methodology/statistical_limitations.md` | Attribution, measurement, statistical, era and scope limits |
| `methodology/validation_protocol.md` | Reproduction, testing and release checks |

## Distribution

| Path | Contents |
|---|---|
| `distribution/installation.md` | Windows, macOS, Linux, browser and office installation |
| `distribution/licensing.md` | OFL 1.1, upstream Public Sans notice, Reserved Font Name audit |
| `distribution/browser_compatibility.md` | Shaping environments and stylistic-set enablement |
| `validation_report.md` | Complete automated test, installation and rendering report |
