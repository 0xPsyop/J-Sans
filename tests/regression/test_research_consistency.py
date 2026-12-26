#!/usr/bin/env python3
"""Aggregate research-consistency checks (stylistic similarity, NOT authenticity).

For each implemented rule we measure whether a synthetic corpus of 180 fixtures
moves the corresponding aggregate statistic toward the validated EP distribution
rather than the correspondent baseline. Exact per-message rates are not expected:
the test compares directional movement of aggregate features.
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src" / "transformation_engine"))
from engine import load_rules, transform

FIXTURES = json.loads((ROOT / "tests" / "fixtures" / "sentences.json").read_text(encoding="utf-8"))
TEXTS = [t for items in FIXTURES["categories"].values() for t in items]
DB = load_rules()
SEEDS = (1, 7, 42, 2008, 2019)


def measure(profile: str, intensity: str = "medium"):
    outs = [transform(t, profile=profile, intensity=intensity, seed=s)["transformed"]
            for s in SEEDS for t in TEXTS]
    n = len(outs)
    m = {"n": n}
    m["msg_lower"] = sum(1 for t in outs if t[:1].islower() and t[:1].isalpha()) / n
    m["sent_lower"] = sum(
        sum(1 for s in re.split(r"(?<=[.!?])\s+", t.strip()) if s[:1].islower())
        for t in outs
    ) / max(1, sum(len(re.split(r"(?<=[.!?])\s+", t.strip())) for t in outs))
    m["short_le50"] = sum(1 for t in outs if len(t) <= 50) / n
    m["single_sentence"] = sum(1 for t in outs if len(re.split(r"(?<=[.!?])\s+", t.strip())) == 1) / n
    m["greeting"] = sum(1 for t in outs if re.match(r"^(hi|hello|hey|dear|good morning)\b", t, re.I)) / n
    m["exclamation"] = sum(1 for t in outs if "!" in t) / n
    m["allcaps"] = sum(1 for t in outs if re.search(r"\b[A-Z]{3,}\b", t)) / n
    m["comma_median"] = sorted(len(re.findall(r",", t)) for t in outs)[n // 2]
    m["comma_mean"] = sum(len(re.findall(r",", t)) for t in outs) / n
    m["double_comma_msg"] = sum(1 for t in outs if ",," in t) / n
    m["double_period_msg"] = sum(1 for t in outs if ".." in t) / n
    m["space_before_comma"] = sum(1 for t in outs if re.search(r"[A-Za-z] ,", t)) / n
    # Apostrophe-less contractions among supported canonical contraction tokens.
    canonical_forms = {c["canonical"].replace("’", "'").lower() for c in DB["style"]["contraction_forms"]}
    plain_forms = {c["plain"].lower() for c in DB["style"]["contraction_forms"]}
    contraction_tokens = 0
    plain_tokens = 0
    for t in outs:
        for w in re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)?", t.lower()):
            w = w.replace("’", "'")
            if w in canonical_forms or w in plain_forms:
                contraction_tokens += 1
                if w in plain_forms:
                    plain_tokens += 1
    m["contraction_plain_rate"] = plain_tokens / contraction_tokens if contraction_tokens else 0.0
    # Mean sentence length in tokens (research finding: normal, ~14.6 tokens).
    all_sents = [s for t in outs for s in re.split(r"(?<=[.!?])\s+", t.strip())]
    m["mean_sentence_tokens"] = sum(len(s.split()) for s in all_sents) / max(1, len(all_sents))
    return m


def test_core_aggregate_moves_toward_validated_profile():
    m = measure("core", "heavy")
    assert m["msg_lower"] > 0.55, m["msg_lower"]
    assert m["greeting"] < 0.02, m["greeting"]
    assert m["short_le50"] > 0.50, m["short_le50"]
    assert m["single_sentence"] > 0.65, m["single_sentence"]
    assert m["exclamation"] < 0.05, m["exclamation"]
    assert m["allcaps"] < 0.05, m["allcaps"]
    # Comma frequency is NOT globally inflated (validated median 0).
    assert m["comma_median"] == 0, m["comma_median"]


def test_era_profiles_move_in_opposite_directions():
    y = measure("yahoo", "medium")
    b = measure("blackberry", "medium")
    assert y["msg_lower"] > b["msg_lower"], (y["msg_lower"], b["msg_lower"])
    assert y["double_comma_msg"] > b["double_comma_msg"], (y["double_comma_msg"], b["double_comma_msg"])
    assert y["space_before_comma"] > b["space_before_comma"]
    assert b["contraction_plain_rate"] > y["contraction_plain_rate"], (b["contraction_plain_rate"], y["contraction_plain_rate"])
    assert "experimental_double_period" not in {
        c["rule_id"] for c in transform("we should go now.. then call", profile="blackberry", intensity="heavy", seed=1)["changes"]
    }


def test_sentence_length_not_deliberately_shortened():
    original = TEXTS
    orig_sents = [s for t in original for s in re.split(r"(?<=[.!?])\s+", t.strip())]
    orig_mean = sum(len(s.split()) for s in orig_sents) / max(1, len(orig_sents))
    transformed = measure("core", "medium")["mean_sentence_tokens"]
    # Research finding: EP sentence length is normal (mean 14.6 vs 14.8);
    # brevity comes from fewer sentences, not shorter sentences.
    assert transformed >= 0.85 * orig_mean, (transformed, orig_mean)


def test_report_values_are_documented():
    consistency = ROOT / "releases" / "RESEARCH_CONSISTENCY.md"
    validation = ROOT / "docs" / "validation_report.md"
    if not consistency.exists() or not validation.exists():
        pytest.skip("reports generated by scripts/generate_validation_report.py")
    assert "stylistic similarity" in consistency.read_text(encoding="utf-8").lower()
    vtext = validation.read_text(encoding="utf-8")
    assert "0.9153" in vtext and "0.912" in vtext
