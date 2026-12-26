#!/usr/bin/env python3
"""
sv2_punct.py -- Phase 2: statistical validation of punctuation & orthography.

For each characteristic: message-level rates with Wilson CIs, Fisher exact,
Katz rate-ratio CI, Cohen's h, Mann-Whitney + rank-biserial, thread-aware
(cluster) bootstrap CIs, BH-FDR within the feature family, univariate AUC
(direction-agnostic, = practical distinctiveness), concentration (per-recipient,
per-year), length-bucket breakdowns and era breakdowns.

Writes work/sv2_punct.json and the manual-inspection dump for ambiguous
contraction forms (work/sv2_inspect_contractions.txt).
"""
import json, sys, re, math
from collections import Counter, defaultdict
import numpy as np
from scipy import stats as sps
from sklearn.metrics import roc_auc_score
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import (CONTRACTIONS, AMBIGUOUS_PLAIN, prop_compare, wilson,
                        mannwhitney, bh_fdr, cluster_bootstrap_rate, extract_features,
                        sentences_a, tokens)

DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
MSGS = DATA["messages"]
SENT_LENS = {int(k): v for k, v in DATA["sent_lens_a"].items()}
EP = [m for i, m in enumerate(MSGS) if m["corpus"] == "ep"]
OC = [m for i, m in enumerate(MSGS) if m["corpus"] == "oc"]
for m in EP + OC:
    m["sent_lens"] = SENT_LENS[int(m["idx"])] if "idx" in m else m.get("sent_lens_a", [])
# attach indices
ALL = EP + OC
for i, m in enumerate(ALL):
    m["_i"] = i

R = {}  # results

# ------------------------------------------------------------ helpers
def auc_dir(x_ep, x_oc):
    """Direction-agnostic univariate AUC of a per-message measure."""
    v = np.array(x_ep + x_oc, dtype=float)
    y = np.array([1] * len(x_ep) + [0] * len(x_oc))
    if np.all(v == v[0]):
        return 0.5
    a = roc_auc_score(y, v)
    return max(a, 1 - a)

def bin_feature(name, ep_vals, oc_vals, thread_key="thread_conv", extra=None):
    """Full comparison block for a binary per-message feature."""
    k1 = sum(ep_vals); n1 = len(ep_vals)
    k2 = sum(oc_vals); n2 = len(oc_vals)
    blk = prop_compare(k1, n1, k2, n2)
    keys = [m[thread_key] for m in EP]
    blk["ep_thread_boot"] = cluster_bootstrap_rate(keys, ep_vals)
    blk["oc_thread_boot"] = cluster_bootstrap_rate([m[thread_key] for m in OC], oc_vals)
    blk["auc"] = auc_dir(ep_vals, oc_vals)
    blk["mw"] = mannwhitney(ep_vals, oc_vals)
    if extra:
        blk.update(extra)
    return blk

def cont_feature(name, ep_vals, oc_vals, per1000=False):
    """Comparison block for a continuous per-message measure."""
    blk = {"mw": mannwhitney(ep_vals, oc_vals),
           "auc": auc_dir(ep_vals, oc_vals)}
    blk["ep_thread_boot"] = cluster_bootstrap_rate([m["thread_conv"] for m in EP], ep_vals)
    blk["oc_thread_boot"] = cluster_bootstrap_rate([m["thread_conv"] for m in OC], oc_vals)
    if per1000:
        blk["note"] = "per-message density scaled to per-1000-token units; pooled-token rates in the original study are shown separately for comparability"
    return blk

def era_split(field_fn, acct="account"):
    """EP-only rates by account era for a binary field."""
    jeep = [m for m in EP if m[acct] == "jeeproject"]
    jeev = [m for m in EP if m[acct] == "jeevacation"]
    k1 = sum(field_fn(m) for m in jeep); k2 = sum(field_fn(m) for m in jeev)
    blk = prop_compare(k2, len(jeev), k1, len(jeep))  # RR = late/early
    blk["jeeproject"] = {"k": k1, "n": len(jeep), "rate": k1 / len(jeep)}
    blk["jeevacation"] = {"k": k2, "n": len(jeev), "rate": k2 / len(jeev)}
    return blk

def by_length_bucket(field_fn, buckets=((0, 50), (51, 100), (101, 300), (301, 10**6))):
    out = []
    for lo, hi in buckets:
        ep_b = [m for m in EP if lo <= m["chars"] <= hi]
        oc_b = [m for m in OC if lo <= m["chars"] <= hi]
        if len(ep_b) < 10 or len(oc_b) < 10:
            out.append({"bucket": f"{lo}-{hi}", "ep_n": len(ep_b), "oc_n": len(oc_b)})
            continue
        k1 = sum(field_fn(m) for m in ep_b); k2 = sum(field_fn(m) for m in oc_b)
        blk = prop_compare(k1, len(ep_b), k2, len(oc_b))
        out.append({"bucket": f"{lo}-{hi}" if hi < 10**6 else f">{lo}",
                    "ep_n": len(ep_b), "oc_n": len(oc_b),
                    "ep_rate": blk["ep"]["rate"], "oc_rate": blk["oc"]["rate"],
                    "rate_ratio": blk["rate_ratio"], "p": blk["p_fisher"]})
    return out

# recipient map (anonymised labels; consistent across the study)
recv_counts = Counter()
for m in EP:
    if m["origin"] == "own":
        recv_counts[m["recv_email"].lower().strip() or m["recv_name"].lower()] += 1
recv_map = {}
for i, (k, c) in enumerate(recv_counts.most_common()):
    recv_map[k] = f"R{i+1:02d}"
json.dump({v: {"key": k, "n_msgs": c} for k, v in recv_map.items()},
          open("/home/z/my-project/work/sv2_recipient_map.json", "w"), indent=1)

def per_recipient(field_fn, min_n=30):
    """Rate of a binary feature by recipient (EP own messages only)."""
    per = defaultdict(lambda: [0, 0])
    for m in EP:
        if m["origin"] != "own":
            continue
        key = m["recv_email"].lower().strip() or m["recv_name"].lower()
        per[key][0] += field_fn(m); per[key][1] += 1
    rows = []
    for key, (k, n) in per.items():
        if n >= min_n:
            _, lo, hi = wilson(k, n)
            rows.append({"recipient": recv_map[key], "k": k, "n": n,
                         "rate": k / n, "wilson": [lo, hi]})
    rows.sort(key=lambda r: -r["rate"])
    total_k = sum(v[0] for v in per.values())
    total_n = sum(v[1] for v in per.values())
    top = rows[0] if rows else None
    return {"per_recipient": rows, "overall": {"k": total_k, "n": total_n},
            "top_recipient_share_of_k": (top["k"] / total_k) if top and total_k else None,
            "top_recipient_share_of_n": (top["n"] / total_n) if top and total_n else None}

def per_year(field_fn, corp="ep"):
    ys = defaultdict(lambda: [0, 0])
    src = EP if corp == "ep" else OC
    for m in src:
        if m.get("year"):
            ys[m["year"]][0] += field_fn(m); ys[m["year"]][1] += 1
    return {str(y): {"k": v[0], "n": v[1], "rate": v[0] / v[1]} for y, v in sorted(ys.items()) if v[1] >= 5}

# ================================================================ 2.1 double commas
dc = {}
dc["message_presence"] = bin_feature("double_comma",
                                     [m["double_comma"] for m in EP],
                                     [m["double_comma"] for m in OC])
dc["per_1000_tokens"] = {
    "ep": sum(m["commas"] for m in EP) and (sum(1 for m in EP for _ in range(0)) or None),
}
# occurrences per 1000 tokens (pooled for reference only, plus per-message mean)
dc_pooled_ep = sum(m["double_comma_count"] for m in EP) / max(sum(m["n_tokens"] for m in EP), 1) * 1000
dc_pooled_oc = sum(m["double_comma_count"] for m in OC) / max(sum(m["n_tokens"] for m in OC), 1) * 1000
dc["occurrences_per_1000_tokens_pooled"] = {"ep": dc_pooled_ep, "oc": dc_pooled_oc,
                                            "note": "pooled reference only; inference from per-message analyses"}
dc["occurrences_per_message_dist"] = {
    "ep": dict(Counter(m["double_comma_count"] if m["double_comma_count"] <= 3 else "4+" for m in EP)),
    "oc": dict(Counter(m["double_comma_count"] if m["double_comma_count"] <= 3 else "4+" for m in OC))}
dc["mean_occurrences_per_message"] = cont_feature(
    "dc_count", [float(m["double_comma_count"]) for m in EP], [float(m["double_comma_count"]) for m in OC])

# positional micro-analysis on raw text
def dc_positions(corp):
    out = Counter()
    for m in corp:
        t = m["text"]
        for mm in re.finditer(r",{2,}", t):
            run = mm.group(0)
            s, e = mm.start(), mm.end()
            prev = t[s - 1] if s > 0 else "^"
            nxt = t[e] if e < len(t) else "$"
            out["total_runs"] += 1
            out[f"runlen_{min(len(run), 3)}" if len(run) < 4 else "runlen_4+"] += 1
            out["prev_space" if prev in " \t\n" else "prev_nonspace"] += 1
            out["next_space" if nxt in " \t\n" else ("next_end" if nxt == "$" else "next_nonspace")] += 1
            # sentence-ending? run followed by terminal punct or end/newline
            out["at_sentence_end" if nxt in "$\n" or (e < len(t) and t[e] in ".!?") else "mid_sentence"] += 1
    return dict(out)
dc["positions_ep"] = dc_positions(EP)
dc["positions_oc"] = dc_positions(OC)

# replaces conventional comma? fraction of comma runs that are length 2 (i.e. doubled single comma)
tot = dc["positions_ep"].get("total_runs", 0)
dc["runlen_share_ep"] = {k: v / tot for k, v in dc["positions_ep"].items() if k.startswith("runlen_")}

dc["era"] = era_split(lambda m: m["double_comma"])
dc["by_length"] = by_length_bucket(lambda m: m["double_comma"])
dc["per_recipient"] = per_recipient(lambda m: m["double_comma"])
dc["per_year_ep"] = per_year(lambda m: m["double_comma"])
# multiple double commas in same message
multi_ep = sum(1 for m in EP if m["double_comma_count"] >= 2)
multi_oc = sum(1 for m in OC if m["double_comma_count"] >= 2)
dc["messages_with_2plus_runs"] = {"ep": [multi_ep, len(EP)], "oc": [multi_oc, len(OC)]}
R["double_comma"] = dc

# ================================================================ 2.2 comma frequency & placement
cm = {}
cm["per_message_mw"] = mannwhitney([float(m["commas"]) for m in EP], [float(m["commas"]) for m in OC])
cm["per_message_dist"] = {
    "ep": {"mean": np.mean([m["commas"] for m in EP]).item(),
           "median": float(np.median([m["commas"] for m in EP])),
           "p75": float(np.percentile([m["commas"] for m in EP], 75)),
           "p95": float(np.percentile([m["commas"] for m in EP], 95)),
           "zero_rate": float(np.mean([m["commas"] == 0 for m in EP]))},
    "oc": {"mean": np.mean([m["commas"] for m in OC]).item(),
           "median": float(np.median([m["commas"] for m in OC])),
           "p75": float(np.percentile([m["commas"] for m in OC], 75)),
           "p95": float(np.percentile([m["commas"] for m in OC], 95)),
           "zero_rate": float(np.mean([m["commas"] == 0 for m in OC]))}}
# per-sentence commas (messages with >=1 sentence; per-message sentence-level density)
cm["commas_per_sentence_mean_ep"] = float(np.mean([m["commas"] / max(m["n_sents_a"], 1) for m in EP]))
cm["commas_per_sentence_mean_oc"] = float(np.mean([m["commas"] / max(m["n_sents_a"], 1) for m in OC]))
# density per 1000 tokens per message
dens_ep = [m["commas"] / max(m["n_tokens"], 1) * 1000 for m in EP]
dens_oc = [m["commas"] / max(m["n_tokens"], 1) * 1000 for m in OC]
cm["density_per_1000tokens"] = cont_feature("comma_density", dens_ep, dens_oc, per1000=True)
cm["density_per_1000tokens"]["ep_mean"] = float(np.mean(dens_ep))
cm["density_per_1000tokens"]["oc_mean"] = float(np.mean(dens_oc))
cm["pooled_per_1000tokens_reference"] = {"ep": sum(m["commas"] for m in EP) / sum(m["n_tokens"] for m in EP) * 1000,
                                         "oc": sum(m["commas"] for m in OC) / sum(m["n_tokens"] for m in OC) * 1000}

# comma placement micro-analysis
def comma_placement(corp):
    out = Counter()
    for m in corp:
        t = m["text"]
        out["total_commas"] += t.count(",")
        out["space_before"] += len(re.findall(r"\s,", t))
        out["glued_after"] += len(re.findall(r",\S", t))
        out["line_start"] += len(re.findall(r"(?:^|\n)[ \t]*,", t))
        out["comma_space_comma"] += len(re.findall(r",\s+,", t))
        # first comma relative position within its sentence
        for s in sentences_a(t):
            st = tokens(s)
            if "," in s and len(st) >= 3:
                pos = s.find(",")
                out["first_comma_pos_sum"] += pos / max(len(s), 1)
                out["first_comma_n"] += 1
    return dict(out)
cm["placement_ep"] = comma_placement(EP)
cm["placement_oc"] = comma_placement(OC)

# sentence length vs commas (per-sentence Spearman)
def sent_comma_corr(corp):
    lens, cts = [], []
    for m in corp:
        for s in sentences_a(m["text"]):
            lens.append(len(tokens(s)))
            cts.append(s.count(","))
    rho, p = sps.spearmanr(lens, cts)
    return {"rho": float(rho), "p": float(p), "n_sents": len(lens)}
cm["sentlen_comma_corr_ep"] = sent_comma_corr(EP)
cm["sentlen_comma_corr_oc"] = sent_comma_corr(OC)

cm["era_density"] = era_split(lambda m: 1 if m["commas"] / max(m["n_tokens"], 1) > 0.05 else 0)
cm["density_mw_by_era"] = {
    "jeeproject_median_density": float(np.median([m["commas"] / max(m["n_tokens"], 1) * 1000 for m in EP if m["account"] == "jeeproject"])),
    "jeevacation_median_density": float(np.median([m["commas"] / max(m["n_tokens"], 1) * 1000 for m in EP if m["account"] == "jeevacation"])),
    "mw": mannwhitney([m["commas"] / max(m["n_tokens"], 1) * 1000 for m in EP if m["account"] == "jeeproject"],
                      [m["commas"] / max(m["n_tokens"], 1) * 1000 for m in EP if m["account"] == "jeevacation"]),
}
cm["per_recipient_highcomma"] = per_recipient(lambda m: 1 if m["commas"] / max(m["n_tokens"], 1) >= 0.08 else 0)
R["comma_frequency"] = cm

# ================================================================ 2.3 contractions
def contraction_tables():
    rows = []
    # aggregate under original definition
    agg = {"ep_plain": 0, "ep_apo": 0, "oc_plain": 0, "oc_apo": 0,
           "jeep_plain": 0, "jeep_apo": 0, "jeev_plain": 0, "jeev_apo": 0,
           "short_plain": 0, "short_apo": 0, "long_plain": 0, "long_apo": 0}
    sentpos = Counter()
    inspect_dump = []
    for key in sorted(CONTRACTIONS):
        ep_plain = sum(m["contr_plain"].get(key, 0) for m in EP)
        ep_apo = sum(m["contr_apo"].get(key, 0) for m in EP)
        oc_plain = sum(m["contr_plain"].get(key, 0) for m in OC)
        oc_apo = sum(m["contr_apo"].get(key, 0) for m in OC)
        jeep_plain = sum(m["contr_plain"].get(key, 0) for m in EP if m["account"] == "jeeproject")
        jeep_apo = sum(m["contr_apo"].get(key, 0) for m in EP if m["account"] == "jeeproject")
        jeev_plain = sum(m["contr_plain"].get(key, 0) for m in EP if m["account"] == "jeevacation")
        jeev_apo = sum(m["contr_apo"].get(key, 0) for m in EP if m["account"] == "jeevacation")
        msgs_ep = sum(1 for m in EP if key in m["contr_plain"] or key in m["contr_apo"])
        short_plain = sum(m["contr_plain"].get(key, 0) for m in EP if m["chars"] <= 50)
        short_apo = sum(m["contr_apo"].get(key, 0) for m in EP if m["chars"] <= 50)
        long_plain = sum(m["contr_plain"].get(key, 0) for m in EP if m["chars"] > 50)
        long_apo = sum(m["contr_apo"].get(key, 0) for m in EP if m["chars"] > 50)
        for a in ("ep_plain",): agg[a] += ep_plain
        agg["ep_apo"] += ep_apo; agg["oc_plain"] += oc_plain; agg["oc_apo"] += oc_apo
        agg["jeep_plain"] += jeep_plain; agg["jeep_apo"] += jeep_apo
        agg["jeev_plain"] += jeev_plain; agg["jeev_apo"] += jeev_apo
        agg["short_plain"] += short_plain; agg["short_apo"] += short_apo
        agg["long_plain"] += long_plain; agg["long_apo"] += long_apo
        if ep_plain + ep_apo + oc_plain + oc_apo > 0:
            rows.append({"form": key, "canonical": CONTRACTIONS[key],
                         "ambiguous_homograph": key in AMBIGUOUS_PLAIN,
                         "ep_plain": ep_plain, "ep_apo": ep_apo,
                         "ep_plain_rate": ep_plain / (ep_plain + ep_apo) if ep_plain + ep_apo else None,
                         "ep_msgs": msgs_ep,
                         "oc_plain": oc_plain, "oc_apo": oc_apo,
                         "oc_plain_rate": oc_plain / (oc_plain + oc_apo) if oc_plain + oc_apo else None,
                         "jeep_plain": jeep_plain, "jeep_apo": jeep_apo,
                         "jeev_plain": jeev_plain, "jeev_apo": jeev_apo,
                         "short_msgs_rate": short_plain / (short_plain + short_apo) if short_plain + short_apo else None,
                         "long_msgs_rate": long_plain / (long_plain + long_apo) if long_plain + long_apo else None})
        # sentence-position & manual-inspection dump for ambiguous plain forms
        if key in AMBIGUOUS_PLAIN:
            for m in EP:
                for s in sentences_a(m["text"]):
                    st = tokens(s)
                    for j, w in enumerate(st):
                        if w.lower() == key:
                            sentpos[f"{key}_sent_initial" if j == 0 else f"{key}_not_initial"] += 1
                            ctx = " ".join(st[max(0, j - 4):j + 5])
                            inspect_dump.append((key, m["_i"], j, ctx))
    return rows, agg, dict(sentpos), inspect_dump

rows, agg, sentpos, inspect_dump = contraction_tables()
ct = {}
ct["aggregate_original_def"] = prop_compare(agg["ep_plain"], agg["ep_plain"] + agg["ep_apo"],
                                           agg["oc_plain"], agg["oc_plain"] + agg["oc_apo"])
# ---- corrected aggregate: false-positive plain forms leave numerator AND denominator ----
from sv2_manual_verdicts import corrected_counts, EP_PER_MSG
ep_false, oc_false = corrected_counts()
ct["aggregate_corrected"] = prop_compare(agg["ep_plain"] - ep_false, (agg["ep_plain"] - ep_false) + agg["ep_apo"],
                                         agg["oc_plain"] - oc_false, (agg["oc_plain"] - oc_false) + agg["oc_apo"])
ct["aggregate_corrected"]["correction_detail"] = {
    "ep_false_positives_removed": ep_false, "oc_false_positives_removed": oc_false,
    "method": "every ambiguous plain occurrence (ill/id/cant/wont) manually classified in context; "
              "standalone-word occurrences are not contractions and are removed from both numerator and denominator",
    "oc_contamination_note": "OC false positives include quoted email-header remnants (Message ID / Exim id) "
                             "inside quoted blocks, which inflate the OC plain-contraction count",
}
# era-corrected EP rates using per-message verdicts
for acct in ("jeeproject", "jeevacation"):
    g = s = 0
    for i, m in enumerate(EP):
        if m["account"] != acct:
            continue
        genu, stand = EP_PER_MSG.get(i, (0, 0))
        g += genu; s += stand
    plain = sum(x["jeep_plain"] if acct == "jeeproject" else x["jeev_plain"] for x in rows)
    apo = sum(x["jeep_apo"] if acct == "jeeproject" else x["jeev_apo"] for x in rows)
    ct.setdefault("era_ep_corrected", {})[acct] = {
        "plain_genuine": plain - s, "apo": apo, "false_removed": s,
        "rate": (plain - s) / max((plain - s) + apo, 1)}
ct["era_ep_corrected"]["prop_compare_late_vs_early"] = prop_compare(
    ct["era_ep_corrected"]["jeevacation"]["plain_genuine"],
    ct["era_ep_corrected"]["jeevacation"]["plain_genuine"] + ct["era_ep_corrected"]["jeevacation"]["apo"],
    ct["era_ep_corrected"]["jeeproject"]["plain_genuine"],
    ct["era_ep_corrected"]["jeeproject"]["plain_genuine"] + ct["era_ep_corrected"]["jeeproject"]["apo"])
ct["aggregate_original_def"]["auc"] = None  # token-level; AUC computed on per-message rates below
# per-message rate version (proper unit of analysis)
pmr_ep = [m["contr_plain_total"] / max(m["contr_plain_total"] + m["contr_apo_total"], 1) for m in EP if m["contr_plain_total"] + m["contr_apo_total"] > 0]
pmr_oc = [m["contr_plain_total"] / max(m["contr_plain_total"] + m["contr_apo_total"], 1) for m in OC if m["contr_plain_total"] + m["contr_apo_total"] > 0]
ct["per_message_rate"] = {"ep_n_msgs_with_contractions": len(pmr_ep), "oc_n_msgs": len(pmr_oc),
                          "mw": mannwhitney(pmr_ep, pmr_oc), "auc": auc_dir(pmr_ep, pmr_oc),
                          "ep_mean": float(np.mean(pmr_ep)) if pmr_ep else None,
                          "oc_mean": float(np.mean(pmr_oc)) if pmr_oc else None}
# corrected (unambiguous-only)
pmr_ep2 = [m["contr_plain_unambig"] / max(m["contr_plain_total"] + m["contr_apo_total"], 1) for m in EP if m["contr_plain_total"] + m["contr_apo_total"] > 0]
pmr_oc2 = [m["contr_plain_unambig"] / max(m["contr_plain_total"] + m["contr_apo_total"], 1) for m in OC if m["contr_plain_total"] + m["contr_apo_total"] > 0]
ct["per_message_rate_unambiguous_only"] = {"ep_n": len(pmr_ep2), "oc_n": len(pmr_oc2),
                                          "mw": mannwhitney(pmr_ep2, pmr_oc2), "auc": auc_dir(pmr_ep2, pmr_oc2),
                                          "ep_mean": float(np.mean(pmr_ep2)) if pmr_ep2 else None,
                                          "oc_mean": float(np.mean(pmr_oc2)) if pmr_oc2 else None,
                                          "ep_pooled_rate": agg["ep_plain"] - sum(0 for _ in ()) }  # placeholder replaced below
ct["per_message_rate_unambiguous_only"]["ep_pooled_rate"] = None
ct["per_message_rate_unambiguous_only"]["note"] = "plain forms that are legitimate standalone words (ill, id, cant, wont) excluded pending manual context verification"
# era rates
ct["era_ep"] = {
    "jeeproject": {"plain": agg["jeep_plain"], "apo": agg["jeep_apo"],
                   "rate": agg["jeep_plain"] / (agg["jeep_plain"] + agg["jeep_apo"]) if agg["jeep_plain"] + agg["jeep_apo"] else None},
    "jeevacation": {"plain": agg["jeev_plain"], "apo": agg["jeev_apo"],
                    "rate": agg["jeev_plain"] / (agg["jeev_plain"] + agg["jeev_apo"]) if agg["jeev_plain"] + agg["jeev_apo"] else None},
}
ct["era_ep"]["prop_compare_late_vs_early"] = prop_compare(agg["jeev_plain"], agg["jeev_plain"] + agg["jeev_apo"],
                                                          agg["jeep_plain"], agg["jeep_plain"] + agg["jeep_apo"])
ct["length_split_ep"] = {
    "short_le50": {"plain": agg["short_plain"], "apo": agg["short_apo"],
                   "rate": agg["short_plain"] / max(agg["short_plain"] + agg["short_apo"], 1)},
    "long_gt50": {"plain": agg["long_plain"], "apo": agg["long_apo"],
                  "rate": agg["long_plain"] / max(agg["long_plain"] + agg["long_apo"], 1)},
}
ct["sentence_position_ambiguous"] = sentpos
ct["inventory"] = rows
# homograph transparency (never counted as deviations)
ct["homographs_never_counted"] = {
    "its_vs_its": {"ep_its": sum(m["homograph_its"] for m in EP), "ep_it_s": sum(m["homograph_its_apo"] for m in EP),
                   "oc_its": sum(m["homograph_its"] for m in OC), "oc_it_s": sum(m["homograph_its_apo"] for m in OC)},
    "were_vs_were": {"ep_were": sum(m["homograph_were"] for m in EP), "ep_we_re": sum(m["homograph_were_apo"] for m in EP),
                     "oc_were": sum(m["homograph_were"] for m in OC), "oc_we_re": sum(m["homograph_were_apo"] for m in OC)},
    "note": "'its' (possessive) and 'were' (past of be) are legitimate words and are NOT counted as apostrophe-less contractions in either the original or this study; counts shown for transparency only.",
}
# manual-inspection dump (local analysis only; not part of deliverables)
with open("/home/z/my-project/work/sv2_inspect_contractions.txt", "w", encoding="utf-8") as f:
    for key, mi, j, ctx in inspect_dump:
        f.write(f"{key}\tmsg{mi}\tpos{j}\t{ctx}\n")
R["contractions"] = ct

# ================================================================ 2.4 double periods
dp = {}
dp["message_presence"] = bin_feature("double_period", [m["double_period"] for m in EP], [m["double_period"] for m in OC])
dp["dot2_exact"] = {
    "ep_msgs": sum(1 for m in EP if m["dot2_exact"] > 0),
    "oc_msgs": sum(1 for m in OC if m["dot2_exact"] > 0),
    "ep_total": sum(m["dot2_exact"] for m in EP),
    "oc_total": sum(m["dot2_exact"] for m in OC),
    "ep_per_1000tok_pooled": sum(m["dot2_exact"] for m in EP) / max(sum(m["n_tokens"] for m in EP), 1) * 1000,
    "oc_per_1000tok_pooled": sum(m["dot2_exact"] for m in OC) / max(sum(m["n_tokens"] for m in OC), 1) * 1000,
}
dp["dot_space_dot"] = {
    "ep_msgs": sum(1 for m in EP if m["dot_space_dot"] > 0),
    "oc_msgs": sum(1 for m in OC if m["dot_space_dot"] > 0),
    "ep_total": sum(m["dot_space_dot"] for m in EP),
    "oc_total": sum(m["dot_space_dot"] for m in OC),
}
dp["longer_runs"] = {
    "dot3": {"ep_msgs": sum(1 for m in EP if m["dot3_exact"] > 0), "oc_msgs": sum(1 for m in OC if m["dot3_exact"] > 0),
             "ep_total": sum(m["dot3_exact"] for m in EP), "oc_total": sum(m["dot3_exact"] for m in OC)},
    "dot4plus": {"ep_msgs": sum(1 for m in EP if m["dot4plus"] > 0), "oc_msgs": sum(1 for m in OC if m["dot4plus"] > 0),
                 "ep_total": sum(m["dot4plus"] for m in EP), "oc_total": sum(m["dot4plus"] for m in OC)},
}
# placement: at end vs mid; preceded by space?
def dp_positions(corp):
    out = Counter()
    for m in corp:
        t = m["text"].strip()
        for mm in re.finditer(r"(?<!\.)\.\.(?!\.)", t):
            s, e = mm.start(), mm.end()
            prev = t[s - 1] if s > 0 else "^"
            nxt = t[e] if e < len(t) else "$"
            out["total"] += 1
            out["at_message_end" if nxt == "$" else "mid_message"] += 1
            out["prev_space" if prev in " \t\n" else "prev_nonspace"] += 1
            out["next_space" if nxt in " \t\n" else ("next_end" if nxt == "$" else "next_nonspace")] += 1
            out["before_capital" if nxt.isupper() else "before_lower_or_end"] += 1
    return dict(out)
dp["positions_ep"] = dp_positions(EP)
dp["positions_oc"] = dp_positions(OC)
dp["per_message_count_dist"] = {
    "ep": dict(Counter(m["dot2_exact"] if m["dot2_exact"] <= 2 else "3+" for m in EP)),
    "oc": dict(Counter(m["dot2_exact"] if m["dot2_exact"] <= 2 else "3+" for m in OC))}
dp["era"] = era_split(lambda m: m["double_period"])
dp["by_length"] = by_length_bucket(lambda m: m["double_period"])
# relationship with double commas (phi correlation)
def phi(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return float(np.corrcoef(x, y)[0, 1])
dc_ep = [m["double_comma"] for m in EP]
dp_ep = [m["double_period"] for m in EP]
dp["corr_with_double_comma_ep"] = {"phi": phi(dc_ep, dp_ep)}
both = sum(1 for a, b in zip(dc_ep, dp_ep) if a and b)
n_ep = len(EP)
dp["corr_with_double_comma_ep"]["contingency_ep"] = {"both": both,
    "dc_only": sum(1 for a, b in zip(dc_ep, dp_ep) if a and not b),
    "dp_only": sum(1 for a, b in zip(dc_ep, dp_ep) if b and not a),
    "neither": sum(1 for a, b in zip(dc_ep, dp_ep) if not a and not b)}
tbl = [[both, sum(1 for a, b in zip(dc_ep, dp_ep) if a and not b)],
       [sum(1 for a, b in zip(dc_ep, dp_ep) if not a and b), sum(1 for a, b in zip(dc_ep, dp_ep) if not a and not b)]]
dp["corr_with_double_comma_ep"]["fisher_p"] = sps.fisher_exact(tbl)[1]
dp["corr_with_double_comma_oc"] = {"phi": phi([m["double_comma"] for m in OC], [m["double_period"] for m in OC])}
dp["terminal_dotrun"] = {
    "ep": prop_compare(sum(1 for m in EP if m["terminal_dotrun"]), len(EP),
                       sum(1 for m in OC if m["terminal_dotrun"]), len(OC))}
R["double_period"] = dp

# ================================================================ 2.5 spaces before commas
sc = {}
sc["per_message_presence"] = bin_feature("space_before_comma",
                                        [1 if m["space_before_comma"] > 0 else 0 for m in EP],
                                        [1 if m["space_before_comma"] > 0 else 0 for m in OC])
sc["counts"] = {
    "ep_total": sum(m["space_before_comma"] for m in EP),
    "oc_total": sum(m["space_before_comma"] for m in OC),
    "ep_pooled_per_1000tok": sum(m["space_before_comma"] for m in EP) / max(sum(m["n_tokens"] for m in EP), 1) * 1000,
    "oc_pooled_per_1000tok": sum(m["space_before_comma"] for m in OC) / max(sum(m["n_tokens"] for m in OC), 1) * 1000,
}
sc["per_message_density"] = cont_feature("sbc_density",
    [m["space_before_comma"] / max(m["n_tokens"], 1) * 1000 for m in EP],
    [m["space_before_comma"] / max(m["n_tokens"], 1) * 1000 for m in OC], per1000=True)
sc["count_dist_per_msg"] = {
    "ep": dict(Counter(m["space_before_comma"] if m["space_before_comma"] <= 2 else "3+" for m in EP)),
    "oc": dict(Counter(m["space_before_comma"] if m["space_before_comma"] <= 2 else "3+" for m in OC))}
# what precedes the space? character class before " ,"
def sbc_preceding(corp):
    out = Counter()
    for m in corp:
        t = m["text"]
        for mm in re.finditer(r"(.)\s+,", t):
            c = mm.group(1)
            out["digit" if c.isdigit() else "letter" if c.isalpha() else "punct" if c in ",.!?;:'-" else "other"] += 1
        # is the " ," part of a comma run " ,,"?
        out["part_of_comma_run"] += len(re.findall(r"\s,,+", t))
        # standalone " ," NOT part of ",," and NOT ", ,"
        out["standalone"] += len(re.findall(r"(?<=[^\s,])\s,(?!\s|,)", t))
    return dict(out)
sc["preceding_char_ep"] = sbc_preceding(EP)
sc["preceding_char_oc"] = sbc_preceding(OC)
sc["era"] = era_split(lambda m: 1 if m["space_before_comma"] > 0 else 0)
sc["by_length"] = by_length_bucket(lambda m: 1 if m["space_before_comma"] > 0 else 0)
sc["per_recipient"] = per_recipient(lambda m: 1 if m["space_before_comma"] > 0 else 0)
sc["per_year_ep"] = per_year(lambda m: 1 if m["space_before_comma"] > 0 else 0)
# relationship to double commas
sc["corr_with_double_comma_ep"] = {"phi": phi([m["double_comma"] for m in EP],
                                              [1 if m["space_before_comma"] > 0 else 0 for m in EP])}
# URL-removal artifact check: URL substitution consumes trailing punctuation and cannot create " ,"; verified by regex semantics
sc["artifact_check"] = "URL removal (re.sub(r'https?://\\S+|www\\.\\S+', ' ')) consumes non-space characters including commas adjacent to URLs; it cannot introduce a space before a comma. Multi-space collapsing runs afterwards and preserves single ' ,'. No artifact pathway identified."
R["space_before_comma"] = sc

# ================================================================ 2.6 orthography family revalidation
fam = {}
def family_entry(name, fn, denom="msg"):
    k1 = sum(fn(m) for m in EP); k2 = sum(fn(m) for m in OC)
    blk = prop_compare(k1, len(EP), k2, len(OC))
    blk["auc"] = auc_dir([fn(m) for m in EP], [fn(m) for m in OC])
    blk["era"] = era_split(fn)
    return blk

fam["msg_initial_lowercase"] = family_entry("msg_initial_lowercase", lambda m: m["msg_initial_lower"])
fam["sent_initial_lowercase"] = family_entry("sent_initial_lowercase", lambda m: 1 if m["sent_lower_a"] > 0 else 0)
# per-sentence rate (original denominator) plus MW on per-message rates
fam["sent_initial_lowercase"]["per_sentence"] = prop_compare(
    sum(m["sent_lower_a"] for m in EP), sum(m["n_sents_a"] for m in EP),
    sum(m["sent_lower_a"] for m in OC), sum(m["n_sents_a"] for m in OC))
fam["sent_initial_lowercase"]["per_sentence"]["auc"] = auc_dir(
    [m["sent_lower_a"] / max(m["n_sents_a"], 1) for m in EP],
    [m["sent_lower_a"] / max(m["n_sents_a"], 1) for m in OC])
fam["i_lowercase"] = family_entry("i_lowercase", lambda m: 1 if m["i_lowercase"] > 0 else 0)
fam["i_lowercase"]["per_token"] = prop_compare(
    sum(m["i_lowercase"] for m in EP), sum(m["i_tokens"] for m in EP),
    sum(m["i_lowercase"] for m in OC), sum(m["i_tokens"] for m in OC))
fam["ellipsis_4plus"] = family_entry("ellipsis_4plus", lambda m: m["ellipsis_4plus"])
fam["exclaim_presence"] = family_entry("exclaim_presence", lambda m: m["exclaim_msg"])
fam["exclaim_per1000"] = cont_feature("exclaim_density",
    [m["exclaims"] / max(m["n_tokens"], 1) * 1000 for m in EP],
    [m["exclaims"] / max(m["n_tokens"], 1) * 1000 for m in OC], per1000=True)
fam["allcaps_presence"] = family_entry("allcaps_presence", lambda m: 1 if m["allcaps_words"] > 0 else 0)
fam["allcaps_per1000"] = cont_feature("allcaps_density",
    [m["allcaps_words"] / max(m["n_tokens"], 1) * 1000 for m in EP],
    [m["allcaps_words"] / max(m["n_tokens"], 1) * 1000 for m in OC], per1000=True)
fam["contraction_plain_presence"] = family_entry("contraction_plain_presence",
    lambda m: 1 if m["contr_plain_total"] > 0 else 0)
fam["question_sentence_rate"] = family_entry("question_sentence_rate", lambda m: 1 if m["questions_a"] > 0 else 0)
fam["question_sentence_rate"]["per_sentence"] = prop_compare(
    sum(m["questions_a"] for m in EP), sum(m["n_sents_a"] for m in EP),
    sum(m["questions_a"] for m in OC), sum(m["n_sents_a"] for m in OC))
fam["question_marks_per1000"] = cont_feature("qm_density",
    [m["question_marks"] / max(m["n_tokens"], 1) * 1000 for m in EP],
    [m["question_marks"] / max(m["n_tokens"], 1) * 1000 for m in OC], per1000=True)
fam["no_terminal_punct"] = family_entry("no_terminal_punct", lambda m: m["no_terminal_punct"])
fam["ellipsis_3"] = family_entry("ellipsis_3", lambda m: m["ellipsis"])

# BH-FDR across the primary family p-values
names = list(fam.keys())
pvals = []
for n in names:
    v = fam[n]
    p = v.get("p_fisher", v.get("mw", {}).get("p")) if isinstance(v, dict) else None
    if p is None and "per_message_rate" in v:
        p = v["per_message_rate"].get("mw", {}).get("p")
    pvals.append(p if p is not None else 1.0)
qs = bh_fdr([float(p) for p in pvals])
for n, q in zip(names, qs):
    fam[n]["q_bh"] = float(q)
R["orthography_family"] = fam

json.dump(R, open("/home/z/my-project/work/sv2_punct.json", "w"), indent=1, ensure_ascii=False, default=float)
print("written work/sv2_punct.json")
print("double comma:", json.dumps(R["double_comma"]["message_presence"], indent=1, default=float)[:600])
print("contraction agg:", json.dumps(R["contractions"]["aggregate_original_def"], indent=1, default=float)[:600])
print("ambiguous dump lines:", len(open('/home/z/my-project/work/sv2_inspect_contractions.txt').readlines()))
