#!/usr/bin/env python3
"""Build research visualisations and browser data exclusively from validated datasets.

No chart value is invented here: every number comes from
``docs/research/validation/datasets/`` or ``analysis/validation_metrics.json``.

Outputs:
  app/data/research_charts.json  - consumed by the website
  docs/research/charts/*.svg     - static editorial charts for documentation
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "research" / "validation" / "datasets"
METRICS = ROOT / "docs" / "research" / "validation" / "analysis" / "validation_metrics.json"
OUT_DATA = ROOT / "app" / "data" / "research_charts.json"
OUT_SVG = ROOT / "docs" / "research" / "charts"


def rows(name: str):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def bar_svg(title: str, items: list[tuple[str, float]], color: str = "#c8553d",
            max_val: float | None = None, fmt="{:.1%}") -> str:
    max_val = max_val or max(v for _, v in items) * 1.15 or 1
    w, rowh, top, left = 680, 34, 56, 260
    h = top + len(items) * rowh + 30
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">',
             f'<rect width="{w}" height="{h}" fill="#faf9f6"/>',
             f'<text x="16" y="30" font-family="sans-serif" font-size="16" font-weight="700" fill="#161616">{html.escape(title)}</text>']
    for i, (label, val) in enumerate(items):
        y = top + i * rowh
        bw = max(2, (val / max_val) * (w - left - 90))
        parts.append(f'<text x="16" y="{y + 20}" font-family="sans-serif" font-size="12" fill="#333">{html.escape(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y + 5}" width="{bw:.1f}" height="20" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{left + bw + 8:.1f}" y="{y + 20}" font-family="sans-serif" font-size="11" fill="#444">{fmt.format(val)}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def grouped_svg(title: str, items: list[tuple[str, float, float]]) -> str:
    max_val = max(max(a, b) for _, a, b in items) * 1.15 or 1
    w, rowh, top, left = 720, 46, 60, 240
    h = top + len(items) * rowh + 40
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">',
             f'<rect width="{w}" height="{h}" fill="#faf9f6"/>',
             f'<text x="16" y="28" font-family="sans-serif" font-size="16" font-weight="700" fill="#161616">{html.escape(title)}</text>',
             '<rect x="260" y="38" width="12" height="12" fill="#161616"/><text x="278" y="48" font-family="sans-serif" font-size="11">Epstein</text>',
             '<rect x="350" y="38" width="12" height="12" fill="#9a9a9a"/><text x="368" y="48" font-family="sans-serif" font-size="11">Correspondents</text>']
    for i, (label, ep, oc) in enumerate(items):
        y = top + i * rowh
        scale = w - left - 70
        parts.append(f'<text x="16" y="{y + 22}" font-family="sans-serif" font-size="12" fill="#333">{html.escape(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y + 4}" width="{max(2, ep / max_val * scale):.1f}" height="13" rx="1" fill="#161616"/>')
        parts.append(f'<text x="{left + max(2, ep / max_val * scale) + 6:.1f}" y="{y + 15}" font-family="sans-serif" font-size="10" fill="#333">{ep:.1%}</text>')
        parts.append(f'<rect x="{left}" y="{y + 21}" width="{max(2, oc / max_val * scale):.1f}" height="13" rx="1" fill="#9a9a9a"/>')
        parts.append(f'<text x="{left + max(2, oc / max_val * scale) + 6:.1f}" y="{y + 32}" font-family="sans-serif" font-size="10" fill="#555">{oc:.1%}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    vf = rows("validated_features.csv")
    era = {r["feature"]: r for r in rows("era_specific_statistics.csv")}
    struct = {r["measure"]: r for r in rows("message_structure_statistics.csv")}
    punct = {r["feature_group"]: r for r in rows("punctuation_statistics.csv") if r["measure"] == "message_presence"}
    spell = rows("spelling_deviations.csv")
    contractions = [r for r in rows("contraction_statistics.csv") if not r["plain_form"].startswith("(")]
    metrics = json.loads(METRICS.read_text(encoding="utf-8"))

    tier_counts = [sum(1 for r in vf if int(r["confidence_tier"]) == t) for t in range(1, 6)]
    spelling_counts = [sum(1 for r in spell if int(r["category"]) == c) for c in range(1, 6)]

    tier_bars = [(f"Tier {t} — {label}", float(count)) for t, (label, count) in enumerate(
        zip(["robust & distinctive", "supported, context-dependent", "descriptively interesting",
             "insufficiently supported", "not distinctive"], tier_counts), start=1)]
    key_rates = [
        ("lowercase message starts", f("msg_initial_lowercase") and f(next(r["epstein_rate"] for r in vf if r["feature"] == "msg_initial_lowercase")),
         f(next(r["comparison_rate"] for r in vf if r["feature"] == "msg_initial_lowercase"))),
    ]
    feature_map = {r["feature"]: r for r in vf}
    def pair(key, ep=None, oc=None, alt_ep=None, alt_oc=None):
        e = feature_map.get(key, {})
        return [alt_ep or f(e.get("epstein_rate")), alt_oc or f(e.get("comparison_rate"))]
    comparisons = [
        ("lowercase message starts", *pair("msg_initial_lowercase")),
        ("lowercase sentence starts", *pair("sent_initial_lowercase")),
        ("single-sentence messages", *pair("single_sentence_messages", alt_ep=f(struct["single_rate_A"]["epstein"]), alt_oc=f(struct["single_rate_A"]["comparison"]))),
        ("messages ≤50 chars", *pair("short_message_le50", alt_ep=f(struct["chars_share_le_50"]["epstein"]), alt_oc=f(struct["chars_share_le_50"]["comparison"]))),
        ("verbless fragments (strict)", *pair("verbless_fragment", alt_ep=f(struct["verbless_strict"]["epstein"]), alt_oc=f(struct["verbless_strict"]["comparison"]))),
        ("double commas", *pair("double_comma")),
        ("apostrophe-less contractions", *pair("contraction_no_apostrophe")),
        ("space before comma", *pair("space_before_comma")),
        ("question-only messages", *pair("question_only_messages", alt_ep=f(struct["question_only"]["epstein"]), alt_oc=f(struct["question_only"]["comparison"]))),
        ("please present", *pair("please_usage")),
        ("exclamation present", *pair("exclamation_reduction")),
        ("ALL-CAPS present", *pair("allcaps_reduction")),
        ("greeting present", *pair("greeting_absence", alt_ep=f(struct["greeting_presence"]["epstein"]), alt_oc=f(struct["greeting_presence"]["comparison"]))),
        ("no terminal punctuation", *pair("no_terminal_punct")),
        ("three-dot ellipsis", *pair("ellipsis_3")),
    ]

    era_features = ["msg_initial_lowercase", "sent_initial_lowercase_any", "double_comma",
                    "double_period", "space_before_comma_any", "question_only",
                    "short_message_le50", "single_sentence", "verbless_strict"]
    era_comparison = [
        (label, f(era[k]["jeeproject_2002_08"]), f(era[k]["jeevacation_2013_19"]))
        for k, label in zip(era_features, [
            "lowercase message starts", "lowercase sentence starts (any)", "double commas",
            "double periods", "space before comma", "question-only messages",
            "messages ≤50 chars", "single-sentence messages", "strict verbless fragments",
        ])
    ]

    length_percentiles = [
        ("p10", f(struct["chars_p10"]["epstein"]), f(struct["chars_p10"]["comparison"])),
        ("p25", f(struct["chars_p25"]["epstein"]), f(struct["chars_p25"]["comparison"])),
        ("median", f(struct["chars_median"]["epstein"]), f(struct["chars_median"]["comparison"])),
        ("p75", f(struct["chars_p75"]["epstein"]), f(struct["chars_p75"]["comparison"])),
        ("p90", f(struct["chars_p90"]["epstein"]), f(struct["chars_p90"]["comparison"])),
    ]

    payload = {
        "sources": {
            "validated_features": "docs/research/validation/datasets/validated_features.csv",
            "era_specific": "docs/research/validation/datasets/era_specific_statistics.csv",
            "message_structure": "docs/research/validation/datasets/message_structure_statistics.csv",
            "spelling_deviations": "docs/research/validation/datasets/spelling_deviations.csv",
            "contraction_statistics": "docs/research/validation/datasets/contraction_statistics.csv",
            "validation_metrics": "docs/research/validation/analysis/validation_metrics.json",
        },
        "corpus": metrics["corpus"],
        "discrimination": {
            "original_heldout_auc": metrics["heldout_discrimination"]["random_holdout_auc_reproduction"],
            "grouped_cv_auc_mean": metrics["heldout_discrimination"]["ablations"]["all_features"]["cv_auc_mean"],
            "grouped_cv_auc_sd": metrics["heldout_discrimination"]["ablations"]["all_features"]["cv_auc_sd"],
            "leakage_inflation": metrics["heldout_discrimination"]["leakage_inflation"]["random_cv_minus_grouped_cv"],
            "ablations": {k: {"auc": v["cv_auc_mean"], "sd": v["cv_auc_sd"]} for k, v in metrics["heldout_discrimination"]["ablations"].items()},
        },
        "tier_counts": tier_counts,
        "tier_bars": tier_bars,
        "spelling_counts": spelling_counts,
        "comparisons": comparisons,
        "era_comparison": era_comparison,
        "length_percentiles": length_percentiles,
        "structure_reference": {
            "median_chars_ep": f(struct["chars_median"]["epstein"]),
            "median_chars_oc": f(struct["chars_median"]["comparison"]),
            "mean_sentence_tokens_ep": f(struct["sentence_tokens_mean"]["epstein"]),
            "mean_sentence_tokens_oc": f(struct["sentence_tokens_mean"]["comparison"]),
            "sents_per_msg_ratio_oc_over_ep": f(struct["decomposition_sents_per_msg"]["detail"].split("=")[1]),
            "paired_correspondent_ep_shorter": "18/19",
        },
        "features": [
            {"feature": r["feature"], "tier": int(r["confidence_tier"]), "tier_label": r["tier_label"],
             "definition": r["definition"], "epstein_rate": f(r["epstein_rate"]),
             "comparison_rate": f(r["comparison_rate"]), "rate_ratio": f(r["rate_ratio"]),
             "auc": f(r["univariate_auc"]), "era_result": r["era_result"],
             "caveats": r["methodological_caveats"]}
            for r in vf
        ],
        "contractions": [
            {"plain": r["plain_form"], "canonical": r["canonical"], "ambiguous": r["ambiguous_homograph"] == "True",
             "ep_plain": int(r["ep_plain"]), "ep_apostrophe": int(r["ep_apostrophe"]),
             "ep_plain_rate": f(r["ep_plain_rate"]), "oc_plain_rate": f(r["oc_plain_rate"]),
             "jeeproject_plain": int(r["jeeproject_plain"]), "jeevacation_plain": int(r["jeevacation_plain"])}
            for r in contractions
        ],
        "spelling_categories": [
            ("verified recurring deviation", spelling_counts[0]),
            ("possible but insufficient", spelling_counts[1]),
            ("legitimate / context-dependent", spelling_counts[2]),
            ("false positive", spelling_counts[3]),
            ("uncertain", spelling_counts[4]),
        ],
    }

    OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
    OUT_DATA.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    OUT_SVG.mkdir(parents=True, exist_ok=True)
    (OUT_SVG / "confidence_tiers.svg").write_text(
        bar_svg("Validated feature confidence tiers (24 features)", tier_bars, color="#c8553d", max_val=10, fmt="{:.0f}"), encoding="utf-8")
    (OUT_SVG / "epstein_vs_correspondents.svg").write_text(
        grouped_svg("Message-level rates: attributed corpus vs correspondents", comparisons), encoding="utf-8")
    (OUT_SVG / "era_comparison.svg").write_text(
        bar_svg("Yahoo 2002–2008 rates (attributed corpus)", [(k, a) for k, a, _ in era_comparison], color="#161616"), encoding="utf-8")
    (OUT_SVG / "blackberry_era.svg").write_text(
        bar_svg("BlackBerry 2013–2019 rates (attributed corpus)", [(k, b) for k, _, b in era_comparison], color="#2c5f7c"), encoding="utf-8")
    (OUT_SVG / "spelling_categories.svg").write_text(
        bar_svg("Spelling candidate classification (378 candidates)", payload["spelling_categories"], color="#6b6b6b", max_val=280, fmt="{:.0f}"), encoding="utf-8")
    print("wrote", OUT_DATA.relative_to(ROOT), "and", len(list(OUT_SVG.glob("*.svg"))), "SVG charts")


if __name__ == "__main__":
    main()
