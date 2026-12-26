#!/usr/bin/env python3
"""Generate the shared, evidence-traceable rule database from validated CSV datasets.

Every rule written here traces back to a row in
``docs/research/validation/datasets/``. No statistic is invented in this script.

Outputs (rules/):
  style_rules.json          - master rule table (all 24 features + spelling family)
  orthographic_rules.json   - casing, contractions, spelling deviations
  punctuation_rules.json    - double comma, comma spacing, double period, restraint
  structural_rules.json     - compression, single-sentence, fragments, greetings
  spelling_deviations.json  - 73 category-1 tokens + canonical mapping + exclusions
  yahoo_profile.json        - Yahoo Webmail 2002-2008 profile
  blackberry_profile.json   - BlackBerry 10 2013-2019 profile
  exclusions.json           - rules/statistics that must NOT be default behaviours

Usage: python scripts/generate_rules.py
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "research" / "validation" / "datasets"
OUT = ROOT / "rules"
OUT.mkdir(exist_ok=True)


def load_csv(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def num(x):
    if x is None or x == "":
        return None
    try:
        return float(x)
    except ValueError:
        return x


def clean_intended(raw: str) -> str:
    """Extract the canonical target word/phrase from a spelling CSV 'intended' cell.

    The validation CSV uses parenthetical annotations for a few complex errors,
    e.g. "regarding (split 're garding')" or "grand ('grad jury')".
    """
    raw = raw.strip()
    if not raw or raw == "?":
        return ""
    base = raw.split("(")[0].strip()
    return base


def build_spelling() -> dict:
    rows = load_csv("spelling_deviations.csv")
    categories = defaultdict(list)
    for r in rows:
        categories[int(r["category"])].append(r)

    verified = categories[1]
    assert len(verified) == 73, f"expected 73 verified deviations, got {len(verified)}"
    by_canonical: dict[str, list[dict]] = defaultdict(list)
    for r in verified:
        canonical = clean_intended(r["intended"])
        if not canonical:
            continue
        entry = {
            "token": r["token"],
            "intended_raw": r["intended"],
            "canonical": canonical,
            "ep_occurrences": int(r["ep_occurrences"]),
            "raw_messages": int(r["raw_messages"]),
            "distinct_texts": int(r["distinct_texts"]),
            "oc_occurrences": int(r["oc_occurrences"]),
            "ep_years": json.loads(r["ep_years"]),
            "ep_accounts": json.loads(r["ep_accounts"]),
            "rationale": r["rationale"],
        }
        by_canonical[canonical].append(entry)

    for canon in by_canonical:
        by_canonical[canon].sort(key=lambda e: (-e["distinct_texts"], -e["ep_occurrences"], e["token"]))

    return {
        "source": "docs/research/validation/datasets/spelling_deviations.csv",
        "source_assessment": "docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "category_counts": {
            "1_verified_recurring_deviation": len(categories[1]),
            "2_possible_but_insufficient": len(categories[2]),
            "3_legitimate_or_context_dependent": len(categories[3]),
            "4_false_positive": len(categories[4]),
            "5_uncertain": len(categories[5]),
            "total_candidates": len(rows),
        },
        "notes": [
            "Only category 1 (verified_recurring_deviation) entries are implemented.",
            "Categories 2-5 are explicitly excluded; see exclusions.json.",
            "Individual tokens are weak evidence; the inventory as a distribution is the signal.",
            "Verified deviations persist across both eras and are typed errors, not export artifacts.",
        ],
        "canonical_to_deviations": dict(sorted(by_canonical.items())),
        "verified_entries": [
            {
                "token": r["token"],
                "canonical": clean_intended(r["intended"]),
                "intended_raw": r["intended"],
                "ep_occurrences": int(r["ep_occurrences"]),
                "distinct_texts": int(r["distinct_texts"]),
                "oc_occurrences": int(r["oc_occurrences"]),
                "ep_years": json.loads(r["ep_years"]),
            }
            for r in verified
        ],
        "excluded_entries": [
            {"token": r["token"], "category": int(r["category"]), "category_label": r["category_label"], "rationale": r["rationale"]}
            for r in rows if int(r["category"]) != 1
        ],
    }


# Mapping from validation feature names to implementation metadata.
FEATURE_SPEC = {
    "msg_initial_lowercase": {
        "id": "core_lowercase_message_openings", "group": "orthographic",
        "era": "stable", "tier": 1, "implementation": "opentype_and_transformer",
        "opentype_feature": "calt", "enabled_by_default": True, "intensity": "light",
        "description": "Render an eligible message opening in lowercase; guard proper nouns, acronyms, URLs, emails, numbers and code.",
        "exceptions": ["proper_nouns", "acronyms", "urls", "email_addresses", "numeric_identifiers", "code", "quoted_text"],
    },
    "sent_initial_lowercase": {
        "id": "core_lowercase_sentence_openings", "group": "orthographic",
        "era": "stable", "tier": 1, "implementation": "opentype_and_transformer",
        "opentype_feature": "ss01", "enabled_by_default": True, "intensity": "medium",
        "description": "Render eligible sentence-initial capitals in lowercase; never global-case a proper name or acronym.",
        "exceptions": ["proper_nouns", "acronyms", "urls", "email_addresses", "code"],
    },
    "single_sentence_messages": {
        "id": "struct_single_sentence", "group": "structural",
        "era": "stable", "tier": 1, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": True, "intensity": "medium",
        "description": "Join compatible adjacent clauses into one compact sentence; do not shorten individual sentences (mean 14.6 tokens is normal).",
        "exceptions": ["negation", "qualifications", "questions", "unrelated_topics", "protected_spans"],
    },
    "short_message_le50": {
        "id": "struct_short_message_compression", "group": "structural",
        "era": "stable", "tier": 1, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": True, "intensity": "light",
        "description": "Reduce introductory language, pleasantries and redundancy in three intensity steps relative to the 49-character median reference.",
        "exceptions": ["proper_nouns", "numbers", "dates", "money", "urls", "negation", "conditions", "code"],
    },
    "greeting_absence": {
        "id": "struct_greeting_suppression", "group": "structural",
        "era": "stable", "tier": 1, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": True, "intensity": "light",
        "description": "Suppress generic greetings (Hi,, Hello,, Dear X,) while retaining recipient references and substantive content.",
        "exceptions": ["recipient_references_in_body", "personalised_openings_with_content"],
    },
    "verbless_fragment": {
        "id": "struct_verbless_fragments", "group": "structural",
        "era": "stable", "tier": 1, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "heavy",
        "description": "Optional, constrained conversion of copular noun/adjective phrases into short fragments; never random verb deletion.",
        "exceptions": ["negation", "temporal_conditions", "proper_nouns", "questions", "code"],
    },
    "double_comma": {
        "id": "yahoo_double_comma", "group": "punctuation",
        "era": "yahoo_2002_2008", "tier": 2, "implementation": "opentype_and_transformer",
        "opentype_feature": "ss02", "enabled_by_default": False, "intensity": "medium",
        "description": "Yahoo-era contextual doubled comma replacing a conventional mid-sentence comma (79% exactly two, 67% word,,word position).",
        "exceptions": ["urls", "email_addresses", "code", "numeric_identifiers", "sentence_final_commas", "blackberry_era"],
    },
    "contraction_no_apostrophe": {
        "id": "bb_apostropheless_contractions", "group": "orthographic",
        "era": "blackberry_2013_2019", "tier": 2, "implementation": "opentype_and_transformer",
        "opentype_feature": "ss03", "enabled_by_default": False, "intensity": "medium",
        "description": "BlackBerry-era apostrophe-less contractions, restricted to individually supported forms; protect homographs 'its' and 'were'.",
        "exceptions": ["its_homograph", "were_homograph", "ambiguous_forms_id_ill_wont_cant", "possessives", "urls", "code"],
    },
    "question_only_messages": {
        "id": "bb_question_only_selection", "group": "structural",
        "era": "blackberry_2013_2019", "tier": 2, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "heavy",
        "description": "Optional preference for short question-only replies when the source already contains short questions; never fabricate a question from a statement.",
        "exceptions": ["no_questions_in_source", "factual_statements", "negation", "conditions"],
    },
    "space_before_comma": {
        "id": "yahoo_space_before_comma", "group": "punctuation",
        "era": "yahoo_2002_2008", "tier": 2, "implementation": "opentype_and_transformer",
        "opentype_feature": "ss02", "enabled_by_default": False, "intensity": "medium",
        "description": "Contextual irregular comma spacing: space before a comma after a letter, or comma glued to the following word.",
        "exceptions": ["urls", "email_addresses", "code", "numeric_identifiers", "lists_of_numbers"],
    },
    "please_usage": {
        "id": "restraint_please_reduction", "group": "structural",
        "era": "stable", "tier": 2, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "medium",
        "description": "Cautious removal of generic 'please' markers while preserving meaningful requests and conditions.",
        "exceptions": ["conditional_requests", "negated_requests", "legal_or_formal_contexts"],
    },
    "exclamation_reduction": {
        "id": "restraint_exclamation_reduction", "group": "punctuation",
        "era": "stable", "tier": 2, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": True, "intensity": "light",
        "description": "Replace emphatic exclamation marks with restrained terminal punctuation; never remove question marks or essential punctuation.",
        "exceptions": ["question_marks", "urls", "code", "quotations"],
    },
    "allcaps_reduction": {
        "id": "restraint_allcaps_reduction", "group": "orthographic",
        "era": "stable", "tier": 2, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": True, "intensity": "light",
        "description": "Downcase emphatic ALL-CAPS words while preserving acronyms, codes, abbreviations and proper names.",
        "exceptions": ["acronyms", "codes", "proper_nouns", "urls", "code"],
    },
    "double_period": {
        "id": "experimental_double_period", "group": "punctuation",
        "era": "yahoo_2002_2008", "tier": 3, "implementation": "opentype_and_transformer",
        "opentype_feature": "ss05", "enabled_by_default": False, "intensity": "heavy",
        "description": "Optional Yahoo-era mid-sentence double period; weak discriminator (AUC 0.54), explicitly not a default rule.",
        "exceptions": ["short_messages_le50", "urls", "email_addresses", "code", "numeric_decimals", "ellipses"],
    },
    "comma_rate": {
        "id": "excluded_comma_frequency", "group": "punctuation",
        "era": "stable", "tier": 3, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Aggregation paradox: typical message has zero commas (median 0 vs 2; AUC 0.523). Deliberately NOT implemented as a global insertion rule.",
        "exceptions": ["all"],
    },
    "ellipsis_4plus": {
        "id": "excluded_four_plus_dots", "group": "punctuation",
        "era": "stable", "tier": 3, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "AUC 0.512; period-inflated. Excluded from defaults and from OpenType rules.",
        "exceptions": ["all"],
    },
    "imperative_start": {
        "id": "experimental_imperative_openings", "group": "structural",
        "era": "yahoo_2002_2008", "tier": 3, "implementation": "transformer_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "heavy",
        "description": "Low-priority experimental option; real per-sentence habit (4.96% vs 2.89%) but no message-level separation (16.2% vs 18.8%).",
        "exceptions": ["descriptive_statements", "questions", "negation", "no_message_level_effect"],
    },
    "i_lowercase": {
        "id": "excluded_lowercase_standalone_i", "group": "orthographic",
        "era": "stable", "tier": 4, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Fails message-level FDR (q=0.071; AUC 0.507). Excluded from default transformations.",
        "exceptions": ["all"],
    },
    "question_sentence_rate": {
        "id": "excluded_per_sentence_question_rate", "group": "structural",
        "era": "stable", "tier": 4, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Era-confounded and tagline-contaminated; late-era EP 0.255 vs OC 0.264. Not an era-independent rule.",
        "exceptions": ["all"],
    },
    "ellipsis_3": {
        "id": "excluded_three_dot_ellipsis", "group": "punctuation",
        "era": "stable", "tier": 5, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Not distinctive (14.2% vs 16.3%; AUC 0.511).",
        "exceptions": ["all"],
    },
    "no_terminal_punct": {
        "id": "excluded_missing_terminal_punct", "group": "punctuation",
        "era": "stable", "tier": 5, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Not distinctive (75.0% vs 71.2%; corrected RR 1.13). Shared convention of the correspondence circle.",
        "exceptions": ["all"],
    },
    "signoff_end": {
        "id": "excluded_signoffs", "group": "structural",
        "era": "stable", "tier": 5, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Not distinctive (0.9% vs 0.9%). Never altered automatically.",
        "exceptions": ["all"],
    },
    "sentence_length": {
        "id": "excluded_sentence_length", "group": "structural",
        "era": "stable", "tier": 5, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Not distinctive (mean 14.6 vs 14.8 tokens; within multi-sentence messages EP is marginally longer). Brevity comes from fewer sentences, not shorter ones.",
        "exceptions": ["all"],
    },
    "first_person_rate": {
        "id": "excluded_first_person_manipulation", "group": "structural",
        "era": "stable", "tier": 5, "implementation": "documentation_only",
        "opentype_feature": None, "enabled_by_default": False, "intensity": "none",
        "description": "Not distinctive (RR 1.05). First-person pronouns are never manipulated.",
        "exceptions": ["all"],
    },
}


def build_rules() -> dict:
    vf = load_csv("validated_features.csv")
    era = {r["feature"]: r for r in load_csv("era_specific_statistics.csv")}
    punct = {r["feature_group"]: r for r in load_csv("punctuation_statistics.csv") if r["measure"] == "message_presence"}
    struct = {r["measure"]: r for r in load_csv("message_structure_statistics.csv")}
    contractions = load_csv("contraction_statistics.csv")

    rules = []
    for row in vf:
        key = row["feature"]
        spec = FEATURE_SPEC.get(key)
        if spec is None:
            raise KeyError(f"Unmapped validated feature: {key}")
        ev = {
            "epstein_rate": num(row["epstein_rate"]),
            "comparison_rate": num(row["comparison_rate"]),
            "rate_ratio": num(row["rate_ratio"]),
            "cohens_h": num(row["cohens_h"]),
            "univariate_auc": num(row["univariate_auc"]),
            "p_value": num(row["p_value"]),
            "era_result": row["era_result"],
            "thread_aware_validation": row["thread_aware_validation"],
            "methodological_caveats": row["methodological_caveats"],
            "source": "docs/research/validation/datasets/validated_features.csv",
        }
        if key in era:
            ev["era_yahoo"] = num(era[key]["jeeproject_2002_08"])
            ev["era_blackberry"] = num(era[key]["jeevacation_2013_19"])
        if key in punct:
            ev["ep_thread_bootstrap_ci"] = [num(punct[key]["ep_thread_ci_low"]), num(punct[key]["ep_thread_ci_high"])]
        rule = {
            "id": spec["id"],
            "feature": key,
            "group": spec["group"],
            "tier": int(row["confidence_tier"]),
            "tier_label": row["tier_label"],
            "era": spec["era"],
            "evidence": ev,
            "implementation": spec["implementation"],
            "opentype_feature": spec["opentype_feature"],
            "enabled_by_default": spec["enabled_by_default"],
            "intensity": spec["intensity"],
            "exceptions": spec["exceptions"],
            "description": spec["description"],
            "validated_finding": row["new_validated_finding"],
        }
        rules.append(rule)

    # Supplementary verified spelling family.
    verified = [r for r in load_csv("spelling_deviations.csv") if r["category"] == "1"]
    rules.append({
        "id": "ss04_verified_spelling_deviations",
        "feature": "recurring_spelling_deviations",
        "group": "orthographic",
        "tier": 1,
        "tier_label": "supplementary_verified_inventory",
        "era": "stable",
        "evidence": {
            "verified_deviations": len(verified),
            "error_families": len({clean_intended(r["intended"]) for r in verified}),
            "total_candidates": 378,
            "source": "docs/research/validation/datasets/spelling_deviations.csv",
            "note": "73 verified recurring deviations across ~50 intended-word families; era-persistent; typed errors, not OCR/export artifacts. Individual tokens are weak evidence; the inventory as a distribution is the signal.",
        },
        "implementation": "opentype_and_transformer",
        "opentype_feature": "ss04",
        "enabled_by_default": False,
        "intensity": "medium",
        "exceptions": ["category_2_insufficient", "category_3_legitimate", "category_4_false_positives", "category_5_uncertain", "proper_nouns", "urls", "code"],
        "description": "Imported verbatim from spelling_deviations.csv category 1 only; canonical words display as verified deviations.",
        "validated_finding": "19 of original 20 re-verified (geneve reclassified), plus 54 newly verified = 73 total.",
    })

    # Per-form contraction support table (used by both font builder and transformer).
    contraction_forms = []
    for r in contractions:
        if r["plain_form"].startswith("("):
            continue
        plain = r["plain_form"]
        ambiguous = r["ambiguous_homograph"].lower() == "true"
        # Never collapse to a legitimate homograph or ambiguous plain token.
        safe = (not ambiguous) and plain not in {"its", "were", "cant", "id", "ill", "wont"}
        contraction_forms.append({
            "plain": plain,
            "canonical": r["canonical"],
            "ambiguous_homograph": ambiguous,
            "ep_plain": int(r["ep_plain"]),
            "ep_apostrophe": int(r["ep_apostrophe"]),
            "ep_plain_rate": num(r["ep_plain_rate"]),
            "oc_plain": int(r["oc_plain"]),
            "oc_apostrophe": int(r["oc_apostrophe"]),
            "oc_plain_rate": num(r["oc_plain_rate"]),
            "jeeproject_plain": int(r["jeeproject_plain"]),
            "jeevacation_plain": int(r["jeevacation_plain"]),
            "supported_for_substitution": safe and int(r["ep_plain"]) >= 2,
            "exclude_reason": None if safe and int(r["ep_plain"]) >= 2 else (
                "ambiguous_homograph" if ambiguous or plain in {"cant", "id", "ill", "wont"} else
                "insufficient_per_form_support" if int(r["ep_plain"]) < 2 else "homograph_collision"
            ),
        })

    return {
        "rules": rules,
        "contraction_forms": contraction_forms,
        "structure_reference": {
            "chars_median_ep": num(struct["chars_median"]["epstein"]),
            "chars_median_oc": num(struct["chars_median"]["comparison"]),
            "chars_le50_ep": num(struct["chars_share_le_50"]["epstein"]),
            "chars_le50_oc": num(struct["chars_share_le_50"]["comparison"]),
            "single_sentence_ep": num(struct["single_rate_A"]["epstein"]),
            "single_sentence_oc": num(struct["single_rate_A"]["comparison"]),
            "sentence_tokens_mean_ep": num(struct["sentence_tokens_mean"]["epstein"]),
            "sentence_tokens_mean_oc": num(struct["sentence_tokens_mean"]["comparison"]),
            "sents_per_msg_ratio_oc_over_ep": num(struct["decomposition_sents_per_msg"]["detail"].split("=")[1]),
            "verbless_strict_ep": num(struct["verbless_strict"]["epstein"]),
            "verbless_strict_oc": num(struct["verbless_strict"]["comparison"]),
        },
    }


def by_id(rules):
    return {r["id"]: r for r in rules}


def main():
    spelling = build_spelling()
    bundle = build_rules()
    rules = bundle["rules"]
    rid = by_id(rules)
    by_feature = {r["feature"]: r for r in rules}

    (OUT / "spelling_deviations.json").write_text(json.dumps(spelling, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    master = {
        "schema_version": "1.0",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "primary_source": "docs/research/validation/FINAL_RESEARCH_ASSESSMENT.md",
        "datasets": "docs/research/validation/datasets/",
        "tier_counts": {"1": 6, "2": 7, "3": 4, "4": 2, "5": 5, "supplementary_spelling_family": 1},
        "rules": rules,
        "contraction_forms": bundle["contraction_forms"],
        "structure_reference": bundle["structure_reference"],
    }
    (OUT / "style_rules.json").write_text(json.dumps(master, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for group, filename in [
        ("orthographic", "orthographic_rules.json"),
        ("punctuation", "punctuation_rules.json"),
        ("structural", "structural_rules.json"),
    ]:
        (OUT / filename).write_text(json.dumps({
            "group": group,
            "primary_source": master["primary_source"],
            "rules": [r for r in rules if r["group"] == group],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    era = {r["feature"]: r for r in load_csv("era_specific_statistics.csv")}

    def profile(era_key, title, subtitle, n_messages, rule_ids, notes):
        return {
            "id": era_key,
            "title": title,
            "subtitle": subtitle,
            "source_messages": n_messages,
            "source": "docs/research/validation/datasets/era_specific_statistics.csv",
            "era_rates": {
                feature: {
                    "yahoo_2002_2008": num(row["jeeproject_2002_08"]),
                    "blackberry_2013_2019": num(row["jeevacation_2013_19"]),
                    "era_stability": row["era_stability"],
                }
                for feature, row in era.items()
            },
            "enabled_rule_ids": rule_ids,
            "notes": notes,
        }

    yahoo_ids = [
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "struct_short_message_compression", "struct_single_sentence",
        "struct_greeting_suppression", "restraint_exclamation_reduction",
        "restraint_allcaps_reduction", "ss04_verified_spelling_deviations",
        "yahoo_double_comma", "yahoo_space_before_comma",
    ]
    bb_ids = [
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "struct_short_message_compression", "struct_single_sentence",
        "struct_greeting_suppression", "restraint_exclamation_reduction",
        "restraint_allcaps_reduction", "ss04_verified_spelling_deviations",
        "bb_apostropheless_contractions", "bb_question_only_selection",
    ]
    (OUT / "yahoo_profile.json").write_text(json.dumps(profile(
        "yahoo_2002_2008", "Yahoo Webmail", "2002–2008", 1764, yahoo_ids, [
            "Message-initial lowercase 80.0%; sentence-opening lowercase (presence) 88.1%.",
            "Double commas 27.0% (900 runs, 79% exactly two attached to preceding word, 67% in word,,word position).",
            "Double periods 23.1% (tier 3, optional experimental only).",
            "Space-before-comma 21.0%; apostrophe-less contractions only 6.7% of contraction tokens.",
            "Question-only messages 3.7%.",
            "Structural core (short, single-sentence, verbless, greeting-less, spelling inventory) stable across eras.",
        ]), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (OUT / "blackberry_profile.json").write_text(json.dumps(profile(
        "blackberry_2013_2019", "BlackBerry 10", "2013–2019", 458, bb_ids, [
            "Message-initial lowercase 50.0%; sentence-opening lowercase (presence) 59.0%.",
            "Apostrophe-less contractions rise to 32.6% of contraction tokens (6.7% Yahoo -> 32.6% BB; era RR 4.9).",
            "Question-only messages 15.5% (3.7% Yahoo -> 15.5% BB).",
            "Double commas collapse to 2.2%; double periods 8.3%; space-before-comma 11.8%.",
            "Never apply Yahoo-era double-comma density to this profile.",
            "Per-word contraction support is thin except im, lets and thats; homographs its/were are protected.",
        ]), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    exclusions = {
        "primary_source": master["primary_source"],
        "tier_3_4_5_rules_never_default": [
            {"id": r["id"], "feature": r["feature"], "tier": r["tier"], "reason": r["description"]}
            for r in rules if r["tier"] >= 3
        ],
        "spelling_categories_never_implemented": {
            "2_possible_but_insufficient": spelling["category_counts"]["2_possible_but_insufficient"],
            "3_legitimate_or_context_dependent": spelling["category_counts"]["3_legitimate_or_context_dependent"],
            "4_false_positive": spelling["category_counts"]["4_false_positive"],
            "5_uncertain": spelling["category_counts"]["5_uncertain"],
            "note": "249 frequency-based false positives and 40 possible-but-insufficient entries are never treated as verified errors.",
        },
        "protected_spans": [
            "urls", "email_addresses", "fenced_code_blocks", "inline_code",
            "numeric_identifiers", "money_amounts", "dates", "proper_nouns",
            "acronyms", "file_paths", "quoted_replies",
        ],
        "protected_homographs": ["its", "were", "cant", "id", "ill", "wont"],
        "explicit_non_goals": [
            "Do not globally increase comma frequency (median 0 commas per message).",
            "Do not shorten individual sentences to imitate the corpus (mean 14.6 tokens is normal).",
            "Do not lower case standalone 'i' by default (fails message-level FDR).",
            "Do not manipulate first-person pronoun density or sign-offs.",
            "Do not change ellipsis use or terminal punctuation omission as distinctive markers.",
        ],
    }
    (OUT / "exclusions.json").write_text(json.dumps(exclusions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("Generated rules in", OUT)
    print("  master rules:", len(rules))
    print("  verified spelling deviations:", len(spelling["verified_entries"]),
          "across", len(spelling["canonical_to_deviations"]), "canonical words")
    print("  supported contraction forms:",
          sum(1 for c in bundle["contraction_forms"] if c["supported_for_substitution"]))
    print("  exclusions (tier>=3):", len(exclusions["tier_3_4_5_rules_never_default"]))


if __name__ == "__main__":
    main()
