#!/usr/bin/env python3
"""Create privacy-sanitised public versions of the initial research files.

Preserves all aggregate statistics, methodology, feature definitions, confidence
tiers and reproducible structure. Removes recipient names, subject examples,
corpus text fragments and identifying bigram/trigram excerpts.

The second-stage validation package is already anonymised (R## recipient labels,
no message text) and is preserved verbatim.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INITIAL = ROOT / "docs" / "research" / "initial"

# No recipient or correspondent names are stored in this public script.
# Privacy is enforced structurally by redacting every example/fragment column,
# subject examples, and the recipient summary line rather than by name matching.
RECIPIENT_NAMES: list[str] = []


def redact_text(s: str) -> str:
    out = s
    for name in RECIPIENT_NAMES:
        out = re.sub(re.escape(name), "[REDACTED]", out, flags=re.I)
    return out


def sanitize_corpus_report():
    p = INITIAL / "corpus_report.md"
    lines = p.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines:
        if line.startswith("Top recipients of his attributed mail"):
            out.append("Top recipients of his attributed mail are anonymised in this public version (`R01`–`R19` in the validation package); 19 matched correspondent pairs were used for the paired-length control.")
            continue
        if "archive_sent.csv" in line or "pipeline/parse_corpus.py" in line:
            out.append("[REDACTED — reproduction requires the separately held original archive and parser]")
            continue
        out.append(redact_text(line))
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def sanitize_feature_report():
    p = INITIAL / "feature_confidence_report.md"
    lines = p.read_text(encoding="utf-8").splitlines()
    out = []
    for line in lines:
        if line.startswith("|") and " | example |" in line:
            out.append(line.replace("| example |", "| example |"))
            continue
        # Table rows in sections 1-3 have an 11th column with a corpus example.
        if line.startswith("|") and line.count("|") >= 11 and re.search(r"\|\s*[^|]*\s*\|$", line):
            parts = line.split("|")
            # Keep all statistical columns; redact the final example cell.
            parts[-2] = " [REDACTED] "
            line = "|".join(parts)
        # Section 5 misspelling table: 6 columns, last is a corpus fragment.
        elif line.startswith("| `") and line.count("|") == 5:
            parts = line.split("|")
            parts[-2] = " [REDACTED] "
            line = "|".join(parts)
        if line.startswith("Examples of coined subjects"):
            line = "Coined subject examples are [REDACTED] in this public version; aggregate subject-line statistics are preserved above."
        out.append(redact_text(line))
    p.write_text("\n".join(out) + "\n", encoding="utf-8")


def sanitize_patterns_csv():
    p = INITIAL / "discovered_patterns.csv"
    with p.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        fields = reader.fieldnames
    for r in rows:
        if "example" in r:
            r["example"] = "[REDACTED]"
        for k, v in r.items():
            if isinstance(v, str):
                r[k] = redact_text(v)
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def sanitize_profile_json():
    p = INITIAL / "stylometric_profile.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["purpose"] = "Diagnostic surface-consistency profile (sanitised public version). Aggregate statistics only; no corpus text or recipient identifiers."
    # Keep generic function-word lifts; drop identifying n-gram excerpts.
    lex = d.get("lexical", {})
    lex["bigram_lifts"] = "[REDACTED in public version — aggregate n-gram counts available in the private analysis dataset]"
    lex["trigram_lifts"] = "[REDACTED in public version — aggregate n-gram counts available in the private analysis dataset]"
    lex["topic_unigrams_not_for_auth"] = "[REDACTED in public version — subject-matter vocabulary is not used by the implementation]"
    lex["note"] = "Function-word lifts are generic closed-class terms. Bigram/trigram and topic lists containing corpus fragments or names are redacted."
    for e in d.get("misspellings", {}).get("curated_recurring", []):
        if "example" in e:
            e["example"] = "[REDACTED]"
    subj = d.get("subjects", {})
    subj["coined_examples_safe"] = "[REDACTED]"
    d["corpus"]["source"] = "conservatively attributed sent-mail archive (filename withheld in public version)"
    # Redact any stray names in string values recursively.
    def walk(x):
        if isinstance(x, str):
            return redact_text(x)
        if isinstance(x, list):
            return [walk(i) for i in x]
        if isinstance(x, dict):
            return {k: ("[REDACTED]" if k.lower().startswith("example") else walk(v)) for k, v in x.items()}
        return x
    d = walk(d)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    sanitize_corpus_report()
    sanitize_feature_report()
    sanitize_patterns_csv()
    sanitize_profile_json()
    (INITIAL / "SANITISATION.md").write_text("""# Initial Research — Sanitised Public Versions

The four files in this directory are **sanitised public versions** of the initial
stylometric study. They are provided for transparency of methodology, feature
definitions and aggregate statistics only.

## What was removed

- Recipient names and correspondent identifiers (replaced with `[REDACTED]` or the
  anonymised `R##` labels used in the validation package).
- Subject-line examples and corpus text fragments in reports, CSV `example`
  columns, JSON `misspellings[].example` and `subjects.coined_examples_safe`.
- Bigram/trigram and topic-vocabulary lists that could contain short quoted
  fragments or named entities (aggregate counts are retained where reported).
- The original archive filename/path and any recipient identifiers.

## What was preserved

- Corpus counts, date range, attribution and cleaning methodology.
- All 21 statistical feature measurements, tiers, AUCs, p-values and era tables.
- The 103 automated misspelling candidates (token/intended/counts/tier) without
  their illustrative text fragments.
- Held-out validation metrics and caveats.

## Reproducibility note

Complete reproduction of the initial study requires the separately held original
email archive CSV, its parser, and intermediate parsed blocks
(`work/parsed_blocks.json`), none of which are distributed here. The
second-stage validation package in `../validation/` contains only anonymised
aggregate statistics and is reproduced verbatim.

**Primary source of truth for this project:** `../validation/FINAL_RESEARCH_ASSESSMENT.md`.
""", encoding="utf-8")
    print("sanitised initial research files in", INITIAL)


if __name__ == "__main__":
    main()
