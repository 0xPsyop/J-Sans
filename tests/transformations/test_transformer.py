#!/usr/bin/env python3
"""Synthetic-fixture tests for the local transformation engine (180+ sentences)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src" / "transformation_engine"))
from engine import PROFILE_RULE_SETS, Transformer, load_rules, transform

FIXTURES = json.loads((ROOT / "tests" / "fixtures" / "sentences.json").read_text(encoding="utf-8"))
TEXTS = [t for items in FIXTURES["categories"].values() for t in items]
PROFILES = ("core", "yahoo", "blackberry", "experimental")
INTENSITIES = ("light", "medium", "heavy")

assert len(TEXTS) >= 100, "fixture suite must contain at least 100 synthetic sentences"


def test_fixture_coverage():
    assert len(FIXTURES["categories"]) >= 15
    assert len(TEXTS) >= 150
    for name in ("very_short", "long_paragraphs", "formal_email", "casual_email" if "casual_email" in FIXTURES["categories"] else "casual",
                 "instructions", "questions", "requests", "greetings", "multi_sentence", "fragments",
                 "dates_numbers", "names_proper", "urls_emails", "technical", "negation_qualification"):
        assert FIXTURES["categories"][name], name


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("intensity", INTENSITIES)
def test_all_fixtures_transform_without_error(profile, intensity):
    for text in TEXTS:
        r = transform(text, profile=profile, intensity=intensity, seed=2008)
        assert r["original"] == text
        assert isinstance(r["transformed"], str)
        assert r["stats"]["change_count"] == len(r["changes"])
        for c in r["changes"]:
            assert c["rule_id"] not in {x["id"] for x in load_rules()["exclusions"]["tier_3_4_5_rules_never_default"] if x["tier"] >= 4}


def test_determinism_and_seeded_variation():
    sample = "I'm in town tomorrow, don't worry about the schedule, let's meet at noon, we should discuss it!"
    for profile in PROFILES:
        a = transform(sample, profile=profile, intensity="heavy", seed=42)
        b = transform(sample, profile=profile, intensity="heavy", seed=42)
        assert a["transformed"] == b["transformed"]
        assert a["changes"] == b["changes"]
    variants = {transform(sample, profile="yahoo", intensity="heavy", seed=s)["transformed"] for s in range(1, 25)}
    assert len(variants) >= 2, "seeded variation should produce distinct reproducible outputs"


@pytest.mark.parametrize("text", FIXTURES["categories"]["urls_emails"] + FIXTURES["categories"]["technical"] + FIXTURES["categories"]["dates_numbers"])
def test_protected_spans_never_altered(text):
    protected = re.findall(
        r"https?://[^\s<>]+|\bwww\.[^\s<>]+|\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"
        r"|`[^`\n]+`|```[\s\S]*?```|(?:\b[A-Za-z]:\\|(?<=[\s(])/)[A-Za-z0-9_./\\:\-]+"
        r"|[$€£¥₹]\s?\d[\d,.]*[kKmMbB]?|\b\d[\d,.:]*\b|\b\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b",
        text,
    )
    if not protected:
        return
    for profile in PROFILES:
        out = transform(text, profile=profile, intensity="heavy", seed=7)["transformed"]
        for span in protected:
            assert span in out, f"protected span {span!r} lost in [{profile}]: {out!r}"


def test_negation_and_conditions_preserved():
    for text in FIXTURES["categories"]["negation_qualification"]:
        neg_before = len(re.findall(r"\b(not|never|no|unless|without|cannot|can't|do not|should not)\b", text, re.I))
        for profile in PROFILES:
            out = transform(text, profile=profile, intensity="heavy", seed=11)["transformed"]
            neg_after = len(re.findall(r"\b(not|never|no|unless|without|cannot|can't|dont|do not|should not)\b", out, re.I))
            assert neg_after >= neg_before, f"negation dropped [{profile}]: {text!r} -> {out!r}"


def test_proper_nouns_preserved():
    for text in FIXTURES["categories"]["names_proper"]:
        for name in ["Monday", "Tuesday", "January", "March", "NASA", "Supreme Court", "Washington",
                     "Google", "BlackBerry", "Dr. Smith", "Mr. Jones", "New York", "Caribbean",
                     "Yahoo Mail", "Apple", "Microsoft"]:
            if name in text:
                for profile in PROFILES:
                    out = transform(text, profile=profile, intensity="medium", seed=3)["transformed"]
                    assert name in out, f"proper noun {name!r} altered [{profile}]: {out!r}"


def test_era_specific_behaviour_differs():
    # Yahoo must exhibit double commas far more often than BlackBerry;
    # BlackBerry must exhibit supported apostrophe-less contractions far more often than Yahoo.
    y_dc = bb_dc = y_c = bb_c = 0
    for idx, text in enumerate(TEXTS):
        y = transform(text, profile="yahoo", intensity="medium", seed=100 + idx)
        b = transform(text, profile="blackberry", intensity="medium", seed=100 + idx)
        y_dc += sum(1 for c in y["changes"] if c["rule_id"] == "yahoo_double_comma")
        bb_dc += sum(1 for c in b["changes"] if c["rule_id"] == "yahoo_double_comma")
        y_c += sum(1 for c in y["changes"] if c["rule_id"] == "bb_apostropheless_contractions")
        bb_c += sum(1 for c in b["changes"] if c["rule_id"] == "bb_apostropheless_contractions")
    assert y_dc > bb_dc == 0, (y_dc, bb_dc)
    assert bb_c > y_c, (bb_c, y_c)


def test_excluded_homographs_never_contracted():
    for text in ["it's fine, were ready", "can't talk, I'd prefer, I'll call, won't work"]:
        for profile in PROFILES:
            out = transform(text, profile=profile, intensity="heavy", seed=19)["transformed"]
            assert "its fine" not in out
            assert "cant " not in out and " ill " not in out and "wont" not in out


def test_feature_toggles_are_independent():
    text = "I'm absolutely sure we should discuss this, don't worry!"
    off = transform(text, profile="experimental", intensity="heavy", seed=5,
                    features={"ss04_verified_spelling_deviations": False,
                              "bb_apostropheless_contractions": False,
                              "yahoo_double_comma": False,
                              "restraint_exclamation_reduction": False})
    rules = {c["rule_id"] for c in off["changes"]}
    assert "ss04_verified_spelling_deviations" not in rules
    assert "bb_apostropheless_contractions" not in rules
    assert "yahoo_double_comma" not in rules
    assert "restraint_exclamation_reduction" not in rules
    assert "!" in off["transformed"] and "absolutely" in off["transformed"]


def test_repeated_application_stable_and_no_runaway_punctuation():
    for text in TEXTS[:60]:
        once = transform(text, profile="yahoo", intensity="medium", seed=9)["transformed"]
        twice = transform(once, profile="yahoo", intensity="medium", seed=9)["transformed"]
        assert ",,,," not in twice and "...." not in twice
        # Apply a third time: output should converge (no repeated compounding).
        thrice = transform(twice, profile="yahoo", intensity="medium", seed=9)["transformed"]
        assert len(thrice) <= len(twice) + 20


def test_structural_intensity_scales():
    # Aggregate across long paragraphs: heavier intensity removes more filler and
    # produces fewer sentences (message assembly), with controlled seeded variation.
    lengths, sents, structural = {k: 0 for k in INTENSITIES}, {k: 0 for k in INTENSITIES}, {k: 0 for k in INTENSITIES}
    for idx, long_text in enumerate(FIXTURES["categories"]["long_paragraphs"]):
        for level in INTENSITIES:
            r = transform(long_text, profile="core", intensity=level, seed=2008 + idx)
            lengths[level] += len(r["transformed"])
            sents[level] += len(re.split(r"(?<=[.!?])\s+", r["transformed"].strip()))
            structural[level] += sum(1 for c in r["changes"] if c["category"] == "structural")
    assert lengths["light"] >= lengths["medium"] >= lengths["heavy"], lengths
    assert sents["heavy"] <= sents["light"], sents
    assert structural["light"] <= structural["medium"] <= structural["heavy"], structural


def test_change_log_has_traceable_evidence():
    db = load_rules()
    rule_ids = {r["id"] for r in db["style"]["rules"]}
    r = transform("Hi there, I just wanted to let you know that the meeting is tomorrow!", profile="yahoo", intensity="medium", seed=2008)
    assert r["changes"]
    for c in r["changes"]:
        assert c["rule_id"] in rule_ids
        assert c["category"] in {"orthographic", "punctuation", "structural"}
        assert isinstance(c["evidence"], dict)


def test_greeting_suppression_preserves_recipient_reference():
    out = transform("Dear Alex, the meeting is confirmed.", profile="core", intensity="light", seed=1)["transformed"]
    assert "Alex" in out and "Dear" not in out


def test_experimental_rules_off_by_default():
    for profile in ("core", "yahoo", "blackberry"):
        assert "experimental_double_period" not in PROFILE_RULE_SETS[profile]
        assert "struct_verbless_fragments" not in PROFILE_RULE_SETS[profile]
        assert "experimental_imperative_openings" not in PROFILE_RULE_SETS[profile]
