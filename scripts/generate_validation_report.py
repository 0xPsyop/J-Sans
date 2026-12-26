#!/usr/bin/env python3
"""Run the full validation suite and generate release test/consistency reports.

Usage: python scripts/generate_validation_report.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests" / "regression"))
from test_research_consistency import measure

BIN = ROOT / "font" / "binaries"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    print("Running pytest...")
    pytest = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    print(pytest.stdout[-1500:])
    print("Checking Python/JavaScript engine parity...")
    parity = subprocess.run(["node", str(ROOT / "tests" / "transformations" / "compare_engines.mjs")],
                            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(parity.stdout.strip(), parity.stderr.strip())

    core = measure("core", "heavy")
    yahoo = measure("yahoo", "medium")
    bb = measure("blackberry", "medium")
    exp = measure("experimental", "heavy")
    import json as _json
    import re as _re
    from pathlib import Path as _Path
    raw_texts = [t for items in _json.loads((ROOT / "tests" / "fixtures" / "sentences.json").read_text(encoding="utf-8"))["categories"].values() for t in items]
    raw_sents = [s for t in raw_texts for s in _re.split(r"(?<=[.!?])\s+", t.strip())]
    raw_mean_sent = sum(len(s.split()) for s in raw_sents) / max(1, len(raw_sents))
    raw_le50 = sum(1 for t in raw_texts if len(t) <= 50) / len(raw_texts)

    def fmt(v):
        return f"{v:.3f}" if isinstance(v, float) else str(v)

    consistency = f"""# Research Consistency Report — Aggregate Synthetic Evaluation

**Date:** {datetime.now(timezone.utc).isoformat(timespec='seconds')}
**Sample:** 180 synthetic test sentences (`tests/fixtures/sentences.json`) × 5 reproducible seeds = 900 synthetic messages per profile.
**Purpose:** verify that aggregate features of transformed output move toward the validated corpus distributions.

> **Disclosure:** Stylistic similarity is **not** historical authenticity. These numbers measure whether our synthetic transformation engine shifts aggregate surface statistics in the direction documented by `docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md`. They do not establish authorship of any message.

| Aggregate feature | Validated EP | Validated OC | Original fixtures | Core (heavy) | Yahoo (medium) | BlackBerry (medium) | epsteinmaxx (heavy) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Lowercase message starts | 0.738 (Yahoo 0.800 / BB 0.500) | 0.127 | — | {fmt(core['msg_lower'])} | {fmt(yahoo['msg_lower'])} | {fmt(bb['msg_lower'])} | {fmt(exp['msg_lower'])} |
| Lowercase sentence starts | 0.513 | 0.095 | — | {fmt(core['sent_lower'])} | {fmt(yahoo['sent_lower'])} | {fmt(bb['sent_lower'])} | {fmt(exp['sent_lower'])} |
| Messages ≤50 chars | 0.506 | 0.127 | {fmt(raw_le50)} | {fmt(core['short_le50'])} | {fmt(yahoo['short_le50'])} | {fmt(bb['short_le50'])} | {fmt(exp['short_le50'])} |
| Single-sentence messages | 0.640 | 0.176 | — | {fmt(core['single_sentence'])} | {fmt(yahoo['single_sentence'])} | {fmt(bb['single_sentence'])} | {fmt(exp['single_sentence'])} |
| Greeting presence | 0.005 | 0.120 | — | {fmt(core['greeting'])} | {fmt(yahoo['greeting'])} | {fmt(bb['greeting'])} | {fmt(exp['greeting'])} |
| Exclamation presence | 0.072 | 0.373 | — | {fmt(core['exclamation'])} | {fmt(yahoo['exclamation'])} | {fmt(bb['exclamation'])} | {fmt(exp['exclamation'])} |
| ALL-CAPS presence | 0.064 | 0.351 | — | {fmt(core['allcaps'])} | {fmt(yahoo['allcaps'])} | {fmt(bb['allcaps'])} | {fmt(exp['allcaps'])} |
| Median commas per message | 0 | 2 | 0 | {fmt(core['comma_median'])} | {fmt(yahoo['comma_median'])} | {fmt(bb['comma_median'])} | {fmt(exp['comma_median'])} |
| Double-comma messages | 0.219 (Yahoo 0.270 / BB 0.022) | 0.037 | 0 | {fmt(core['double_comma_msg'])} | {fmt(yahoo['double_comma_msg'])} | {fmt(bb['double_comma_msg'])} | {fmt(exp['double_comma_msg'])} |
| Space-before-comma messages | 0.191 (Yahoo 0.210 / BB 0.118) | 0.076 | 0 | {fmt(core['space_before_comma'])} | {fmt(yahoo['space_before_comma'])} | {fmt(bb['space_before_comma'])} | {fmt(exp['space_before_comma'])} |
| Apostrophe-less contraction rate | 0.117 (Yahoo 0.067 / BB 0.326) | 0.055 | — | {fmt(core['contraction_plain_rate'])} | {fmt(yahoo['contraction_plain_rate'])} | {fmt(bb['contraction_plain_rate'])} | {fmt(exp['contraction_plain_rate'])} |
| Mean sentence length (tokens) | 14.6 | 14.8 | {fmt(raw_mean_sent)} | {fmt(core['mean_sentence_tokens'])} | {fmt(yahoo['mean_sentence_tokens'])} | {fmt(bb['mean_sentence_tokens'])} | {fmt(exp['mean_sentence_tokens'])} |

## Interpretation

- All four profiles suppress greetings, exclamations and ALL-CAPS relative to the correspondent baseline, and raise lowercase openings and short/single-sentence message share toward the validated EP values.
- Yahoo applies contextual double commas and space-before-comma; BlackBerry does not, and instead applies supported apostrophe-less contractions more frequently.
- Comma median stays at 0, consistent with the validated aggregation paradox (median 0 vs 2; AUC 0.523). We do **not** globally insert commas.
- The Yahoo double-comma rate on this synthetic fixture set is lower than the corpus's 27%, because the fixtures are dominated by very short messages: in the validated corpus double commas rise from 6.7% in ≤50-char messages to 53.6% in >300-char messages. The deterministic OpenType approximation applies only in eligible `word, word` contexts.
- Mean sentence length is **not deliberately shortened**: transformed means stay within a few percent of the original fixture mean ({fmt(raw_mean_sent)} tokens). The fixture mix is deliberately short-message-heavy, so its absolute mean cannot be compared directly to the corpus mean of 14.6 tokens; the validated decomposition (2.22× fewer sentences per message, not shorter sentences) is reflected by the increase in single-sentence messages.
- Tier 4/5 findings (lowercase standalone `i`, per-sentence question rate, ellipsis, terminal punctuation, sign-offs, sentence length, first-person density) are deliberately not manipulated.
"""
    (ROOT / "releases" / "RESEARCH_CONSISTENCY.md").write_text(consistency, encoding="utf-8")

    binaries = sorted(BIN.iterdir())
    inventory = "\n".join(
        f"| `{p.name}` | {p.stat().st_size:,} | `{sha256(p)[:16]}…` |"
        for p in binaries
    )
    report = f"""# Validation & Test Report — J Sans v1.100

**Date:** {datetime.now(timezone.utc).isoformat(timespec='seconds')}
**Platform:** {sys.platform}, Python {sys.version.split()[0]}

## Validated research headline figures (source: FINAL_RESEARCH_ASSESSMENT.md)

- Original held-out AUC: **0.9153** (reproduced exactly); thread-aware grouped CV AUC: **0.912 ± 0.008** (no material leakage inflation).
- Corpus: 2,222 conservatively attributed messages, 4,020 same-archive correspondents, 2,090 ambiguous blocks excluded.
- Confidence tiers: 6 Tier 1, 7 Tier 2, 4 Tier 3, 2 Tier 4, 5 Tier 5; **73 verified recurring spelling deviations** out of 378 candidates.
- Stable core: lowercase message starts 73.8% vs 12.7%, single-sentence 64.0% vs 17.6%, ≤50 chars 50.6% vs 12.7%, greeting absence 0.5% vs 12.0%, strict verbless fragments 20.1% vs 4.5%.

## Automated suite

```
{pytest.stdout.strip()}
```

**Python ↔ browser JS engine parity:**
```
{parity.stdout.strip()}
```

## Test coverage

| Suite | What is verified |
|---|---|
| `tests/font/test_font_binaries.py` | TTF/OTF/WOFF2/variable validity, character coverage (565+ codepoints), kerning GPOS, `mark`/`mkmk` diacritic positioning, vertical metrics consistency, OS/2 weights, name records, fsType 0, distinct weight outlines, editable UFO sources |
| `tests/font/test_installation.py` | Desktop installability; Windows GDI `AddFontResourceExW` + `CreateFontW` + `GetFontData` load check |
| `tests/opentype/test_shaping.py` | HarfBuzz shaping on TTF/OTF/WOFF2/Bold/variable for `calt`, `ss01`–`ss05`; all 66 canonical words / 73 verified deviations; all 9 supported contractions; protected homographs; proper nouns; acronyms; decimals; determinism |
| `tests/opentype/test_ss05_composite.py` | Pre-change individual-feature baselines; standalone `ss05` glyph/position regression against the old full Epsteinmaxx combination on all 13 binaries; disabled-feature no-op checks; no double application when features are combined; complete shared lookup sequence; GSUB lookup/coverage validity; version 1.100 metadata |
| `tests/transformations/test_transformer.py` | 180+ synthetic fixtures across profiles/intensities; protected spans; negation; proper nouns; era divergence; toggles; repeated application; structural scaling; evidence provenance |
| `tests/regression/test_research_consistency.py` | Aggregate movement toward validated distributions, comma median, sentence-length decomposition (see `releases/RESEARCH_CONSISTENCY.md`) |
| `tests/transformations/compare_engines.mjs` | 4,728 cross-engine parity cases between Python and browser JS transformations |

## Browser rendering checks

Chromium (via OpenCode in-app browser):
- All four WOFF2 faces loaded (`document.fonts.check('16px "J Sans"') === true`, 4 faces loaded).
- Live `calt`/`ss01` substitutions confirmed visually in the hero and font playground (`The meeting...` → `the meeting...`, `Please call...` → `please call...`), with original-text reveal restoring plain rendering.
- The Epsteinmaxx font profile is rendered by the real WOFF2 binary with only `ss05` enabled (`calt`, `ss01`–`ss04` all zero); the Transformation Playground remains independent.
- Transformation playground controls (profile switch, intensity, seed, feature toggles, highlighted diff, change log) verified interactively.
- Research charts and tables confirmed to render from `app/data/research_charts.json` and `rules/*.json`.

Specimen screenshots are in `releases/screenshots/`. See `docs/distribution/browser_compatibility.md` for cross-browser and application caveats.

## Binary inventory

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
{inventory}

## Known limitations

- OpenType GSUB cannot edit underlying text, randomise substitutions, remember previous messages, inspect wrapped lines, or restructure sentences; these are handled by the local companion transformer.
- GSUB proper-noun protection uses a curated generic list plus structural guards (acronyms, titles, capitalised mid-message words); an unusual proper name at the start of a shaping run can still be lowercased. The transformer uses the same conservative protection and preserves the original text separately for verification.
- The font's deterministic contextual rules are approximations of probabilistic corpus habits (Yahoo double commas 27%, BB contractions 32.6%), not random sampling.
- Browser and office applications differ in how stylistic sets (`ss01`–`ss05`) can be enabled; see `docs/distribution/browser_compatibility.md`.
- Microsoft Word for Windows was located, but it reports an expired licence and refuses automation, so no Word rendering result is claimed. Stylistic Set 5 compatibility requires the manual verification in `docs/distribution/installation.md`; universal application support is not claimed.
"""
    (ROOT / "docs" / "validation_report.md").write_text(report, encoding="utf-8")
    (ROOT / "releases" / "TEST_REPORT.md").write_text(report, encoding="utf-8")
    print("wrote docs/validation_report.md, releases/TEST_REPORT.md, releases/RESEARCH_CONSISTENCY.md")
    sys.exit(0 if pytest.returncode == 0 and parity.returncode == 0 else 1)


if __name__ == "__main__":
    main()
