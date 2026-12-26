# Text transformation engine

Two implementations of the same rule-driven behaviour:

- `app/engine.js` — browser runtime (local only, no API key, no upload).
- `src/transformation_engine/engine.py` — Python reference used by tests and aggregate research-consistency checks.

Both load `rules/style_rules.json`, `rules/spelling_deviations.json` and `rules/exclusions.json`, and are verified identical across **4,728 cases** by `tests/transformations/compare_engines.mjs`.

## Architecture

1. **Tokenizer** (`tokenize`): partitions the input into contiguous atoms classified as `fence`, `inline`, `url`, `email`, `path`, `datetime`, `money`, `number`, `word`, `space` or `punct`. Capitalised words in protected positions, acronyms, titles and a generic proper-noun list are marked `proper`. Only `word`/`space`/`punct` atoms are eligible for editing.
2. **Segment list**: editable atoms plus provenance (`rule`); replacements record before/after snippets and the rule's validated evidence.
3. **Seeded PRNG**: Mulberry32 with a user-visible integer seed (default 2008). Determinism is reproducible; controlled variation approximates measured probabilities. The font itself cannot randomise.
4. **Ordered rule passes** (15 passes): greeting suppression → lowercase message opening → lowercase sentence openings → contractions → verified spelling deviations → Yahoo double comma → Yahoo space-before-comma → epsteinmaxx double period → exclamation restraint → ALL-CAPS restraint → generic "please" reduction → short-message compression → single-sentence composition → verbless fragments → imperative openings → question-only selection.
5. **Output**: `{original, transformed, profile, intensity, seed, changes, enabled_rules, stats}`. The UI renders a word-level LCS diff coloured by rule category plus the full evidence log.

## Profiles and intensity

| Profile | Characteristic behaviour |
|---|---|
| `core` | Era-neutral stable core; no era-specific punctuation or contractions |
| `yahoo` | Adds contextual double commas (27% target) and comma spacing (21% target) |
| `blackberry` | Adds supported contractions (32.6% target) and question-only selection; suppresses Yahoo punctuation |
| `epsteinmaxx` (profile key `experimental`) | Playful combination of both eras plus Tier-3 options; **not** historically accurate for a single period |

Intensity `light` / `medium` / `heavy` scales filler removal, sentence joining, spelling-deviation frequency (0.08 / 0.18 / 0.32) and fragment construction. Every feature can be independently toggled in the browser.

The transformation `epsteinmaxx` profile is deliberately independent of the font's OpenType `ss05` feature. It combines the corresponding transformation rules to produce actual copyable text; it does not activate, configure, or depend on the font's composite GSUB profile.

## Meaning and reversibility guardrails

- Protected spans are never edited: URLs, emails, fenced/inline code, file paths, numbers, dates, times, money, proper nouns, titles, acronyms.
- Negation and conditions (`not`, `never`, `unless`, `if`, `without`, `cannot`) are never dropped by compression or sentence joining.
- Filler phrases are a curated closed list of non-factual openers and verbose paraphrases (`in order to` → `to`, `due to the fact that` → `because`, `at this point in time` → `now`).
- Single-sentence composition joins only compatible adjacent declarative sentences without negations/conditions in the second sentence; it never shortens individual sentences (research finding: mean 14.6 tokens is normal).
- Verbless fragments use three constrained copular patterns plus single-word responses; no random verb deletion.
- Question-only selection never deletes factual statements and never fabricates a question.
- The original text is retained in a separate field; "Reset" restores it; "Copy transformed" copies only the rewritten text.
- Repeated application converges without runaway `,,,,` or `....` (tested).

## What is deliberately absent

Tier 4/5 findings and the aggregation-paradox comma rule are never applied: no lowercase standalone `i`, no global comma insertion, no ellipsis/terminal-punctuation/sign-off manipulation, no first-person pronoun manipulation, no sentence-shortening rule, no four-plus-dot runs.
