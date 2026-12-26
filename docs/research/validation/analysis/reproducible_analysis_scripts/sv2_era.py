#!/usr/bin/env python3
"""
sv2_era.py -- Phase 5: the two writing eras (Yahoo webmail 2002-08 vs
BlackBerry 2013-19).

For each characteristic:
  * EP era rates (account-based split, as in the original study) with Wilson CIs
  * era rate ratio with Katz CI and Cohen's h (effect size)
  * statistical test (Fisher exact)
  * BH-FDR correction over the family of era tests
  * OC correspondent era comparison (date-based) -- did the correspondents
    change across the same calendar period?
  * difference-in-differences (EP era change minus OC era change) with
    thread-aware cluster bootstrap CI -- separates Epstein-specific change
    from period/common change

Caveat handling: associations are reported as associations; device/client is
only one candidate cause (others: age, period, correspondent mix, topics).
Writes work/sv2_era.json.
"""
import json, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import prop_compare, wilson, bh_fdr

DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
MSGS = DATA["messages"]
EP = [m for m in MSGS if m["corpus"] == "ep"]
OC = [m for m in MSGS if m["corpus"] == "oc"]
# date-based era for DiD (apples-to-apples calendar periods)
EP_e, EP_l = [m for m in EP if m["era"] == "early"], [m for m in EP if m["era"] == "late"]
OC_e, OC_l = [m for m in OC if m["era"] == "early"], [m for m in OC if m["era"] == "late"]
# account-based era (matches the original 1764/458 split)
EP_jeep = [m for m in EP if m["account"] == "jeeproject"]
EP_jeev = [m for m in EP if m["account"] == "jeevacation"]

FEATURES = {
    "msg_initial_lowercase": lambda m: m["msg_initial_lower"],
    "sent_initial_lowercase_any": lambda m: 1 if m["sent_lower_a"] > 0 else 0,
    "double_comma": lambda m: m["double_comma"],
    "double_period": lambda m: m["double_period"],
    "ellipsis_3": lambda m: m["ellipsis"],
    "ellipsis_4plus": lambda m: m["ellipsis_4plus"],
    "contraction_plain_msg": lambda m: 1 if m["contr_plain_total"] > 0 else 0,
    "contraction_plain_any_ambig": lambda m: 1 if (m["contr_plain_total"] - m.get("contr_plain_ambig", 0)) > 0 else 0,
    "i_lowercase_any": lambda m: 1 if m["i_lowercase"] > 0 else 0,
    "greeting_start": lambda m: m["greeting_start"],
    "question_only": lambda m: m["question_only"],
    "question_sentence_any": lambda m: 1 if m["questions_a"] > 0 else 0,
    "verbless_fragment": lambda m: m["verbless_short"],
    "verbless_strict": lambda m: m.get("verbless_short_ext", m["verbless_short"]),
    "imperative_any": lambda m: 1 if m["imperative_a"] > 0 else 0,
    "exclaim_any": lambda m: m["exclaim_msg"],
    "allcaps_any": lambda m: 1 if m["allcaps_words"] > 0 else 0,
    "please_any": lambda m: 1 if m["please"] > 0 else 0,
    "space_before_comma_any": lambda m: 1 if m["space_before_comma"] > 0 else 0,
    "no_terminal_punct": lambda m: m["no_terminal_punct"],
    "single_sentence": lambda m: m["single_a"],
    "short_message_le50": lambda m: 1 if m["chars"] <= 50 else 0,
    "signoff": lambda m: m["signoff_end"],
    "link_in_message": lambda m: 1 if m["has_url"] else 0,
}

R = {"n": {"ep_jeeproject": len(EP_jeep), "ep_jeevacation": len(EP_jeev),
           "ep_early_datebased": len(EP_e), "ep_late_datebased": len(EP_l),
           "oc_early_datebased": len(OC_e), "oc_late_datebased": len(OC_l),
           "ep_gap_2009_2012": sum(1 for m in EP if m["era"] == "gap")},
     "era_definition_note": "account-based split (jeeproject/jeevacation) matches the "
     "original study's 1764/458; date-based split (<=2008 vs >=2013) is used for the "
     "correspondent DiD comparison and differs for 32 messages dated 2009-2012",
     "causal_caveat": "all era contrasts are associations; candidates for the cause "
     "include device/client, age, period, correspondent mix and topic mix; the "
     "difference-in-differences analysis removes the common period component"}

rows = []
pvals = []
for name, fn in FEATURES.items():
    k1, n1 = sum(fn(m) for m in EP_jeep), len(EP_jeep)
    k2, n2 = sum(fn(m) for m in EP_jeev), len(EP_jeev)
    blk = prop_compare(k2, n2, k1, n1)  # RR = late/early
    blk["jeeproject"] = {"k": k1, "n": n1, "rate": k1 / n1, "wilson": wilson(k1, n1)[1:]}
    blk["jeevacation"] = {"k": k2, "n": n2, "rate": k2 / n2, "wilson": wilson(k2, n2)[1:]}
    # OC era comparison (date-based)
    k3, n3 = sum(fn(m) for m in OC_e), len(OC_e)
    k4, n4 = sum(fn(m) for m in OC_l), len(OC_l)
    blk["oc_early"] = {"k": k3, "n": n3, "rate": k3 / n3}
    blk["oc_late"] = {"k": k4, "n": n4, "rate": k4 / n4}
    oc_comp = prop_compare(k4, n4, k3, n3)
    blk["oc_era_rr"] = oc_comp["rate_ratio"]
    blk["oc_era_rr_ci"] = oc_comp["rr_ci"]
    blk["oc_era_p"] = oc_comp["p_fisher"]
    # DiD: change in EP minus change in OC (date-based eras), vectorised cluster bootstrap
    ep_e_v = [fn(m) for m in EP_e]; ep_l_v = [fn(m) for m in EP_l]
    oc_e_v = [fn(m) for m in OC_e]; oc_l_v = [fn(m) for m in OC_l]
    def group_arrays(msgs_e, msgs_l, vals_e, vals_l):
        g = defaultdict(lambda: [0.0, 0, 0.0, 0])  # sum_e, n_e, sum_l, n_l
        for m, v in zip(msgs_e, vals_e):
            s = g[m["thread_conv"]]; s[0] += v; s[1] += 1
        for m, v in zip(msgs_l, vals_l):
            s = g[m["thread_conv"]]; s[2] += v; s[3] += 1
        keys = list(g.keys())
        arr = np.array([[g[k][0], g[k][1], g[k][2], g[k][3]] for k in keys])
        return arr
    rng = np.random.default_rng(11)
    A_ep = group_arrays(EP_e, EP_l, ep_e_v, ep_l_v)
    A_oc = group_arrays(OC_e, OC_l, oc_e_v, oc_l_v)
    n_ep_change = A_ep[:, 2].sum() / max(A_ep[:, 3].sum(), 1) - A_ep[:, 0].sum() / max(A_ep[:, 1].sum(), 1)
    n_oc_change = A_oc[:, 2].sum() / max(A_oc[:, 3].sum(), 1) - A_oc[:, 0].sum() / max(A_oc[:, 1].sum(), 1)
    B = 2000
    def boot_changes(A):
        sel = rng.integers(0, len(A), size=(B, len(A)))
        se = A[:, 0][sel]; ne = A[:, 1][sel]; sl = A[:, 2][sel]; nl = A[:, 3][sel]
        early = se.sum(axis=1) / np.maximum(ne.sum(axis=1), 1e-9)
        late = sl.sum(axis=1) / np.maximum(nl.sum(axis=1), 1e-9)
        return late - early
    ep_ch = boot_changes(A_ep)
    oc_ch = boot_changes(A_oc)
    dids = ep_ch - oc_ch
    blk["did"] = {"ep_change": float(n_ep_change), "oc_change": float(n_oc_change),
                   "did": float(n_ep_change - n_oc_change),
                   "did_ci95": [float(np.percentile(dids, 2.5)), float(np.percentile(dids, 97.5))],
                   "interpretation": "did_ci excluding 0 = Epstein-specific change beyond "
                                     "the correspondents' common period change"}
    blk["feature"] = name
    rows.append(blk)
    pvals.append(blk["p_fisher"])

qs = bh_fdr([float(p) for p in pvals])
for r, q in zip(rows, qs):
    r["q_bh"] = float(q)
    # classification of era behaviour
    rr, ci = r["rate_ratio"], r["rr_ci"]
    if rr < 0.75 or rr > 1.34:
        stability = "era-dependent" if q < 0.05 else "era-dependent(ns)"
    elif 0.9 <= rr <= 1.11:
        stability = "stable"
    else:
        stability = "weak drift"
    r["era_stability"] = stability

R["features"] = rows
json.dump(R, open("/home/z/my-project/work/sv2_era.json", "w"), indent=1, default=float)

print(f"{'feature':28s} {'jeep':>6s} {'jeev':>6s} {'eraRR':>6s} {'ci':>16s} {'q':>8s} {'OCearly':>8s} {'OClate':>7s} {'DiD':>7s} {'stab'}")
for r in rows:
    print(f"{r['feature']:28s} {r['jeeproject']['rate']:6.3f} {r['jeevacation']['rate']:6.3f} "
          f"{r['rate_ratio']:6.2f} [{r['rr_ci'][0]:.2f},{r['rr_ci'][1]:.2f}] {r['q_bh']:8.1e} "
          f"{r['oc_early']['rate']:8.3f} {r['oc_late']['rate']:7.3f} "
          f"{r['did']['did']:+7.3f} {r['era_stability']}")
