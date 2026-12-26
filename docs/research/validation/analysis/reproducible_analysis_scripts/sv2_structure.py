#!/usr/bin/env python3
"""
sv2_structure.py -- Phase 3: message-level & structural characteristics.

3.1 message length (full distributions, era, type, correspondent-paired control,
    concentration, length-punctuation relationship)
3.2 single-sentence messages (three segmentation methods + manual audit dump)
3.3 sentence length decomposition (shorter sentences vs fewer sentences)
3.4 verbless fragments (original vs extended-lexicon, typology, audit dump)
3.5 imperative openings (original vs question-filtered, verb inventory)
3.6 greeting behaviour (types, reply-context control)
3.7 remaining structural characteristics

Writes work/sv2_structure.json and audit dumps to work/sv2_inspect_seg.txt,
work/sv2_inspect_verbless.txt, work/sv2_inspect_imperative.txt.
"""
import json, sys, re, math
from collections import Counter, defaultdict
import numpy as np
from scipy import stats as sps
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import (sentences_a, sentences_b, sentences_c, tokens,
                        prop_compare, mannwhitney, cluster_bootstrap_rate,
                        wilson, bh_fdr)

DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
MSGS = DATA["messages"]
SENT_LENS = {int(k): v for k, v in DATA["sent_lens_a"].items()}
EP = [m for i, m in enumerate(MSGS) if m["corpus"] == "ep"]
OC = [m for i, m in enumerate(MSGS) if m["corpus"] == "oc"]
for i, m in enumerate(MSGS):
    m["sent_lens"] = SENT_LENS.get(i, [])
R = {}

def pct(a, q):
    return float(np.percentile(a, q))

def length_stats(corp):
    ch = np.array([m["chars"] for m in corp])
    wd = np.array([m["words"] for m in corp])
    tk = np.array([m["n_tokens"] for m in corp])
    return {"n": len(corp),
            "chars": {"mean": float(ch.mean()), "p10": pct(ch, 10), "p25": pct(ch, 25),
                       "median": float(np.median(ch)), "p75": pct(ch, 75), "p90": pct(ch, 90),
                       "p95": pct(ch, 95), "p99": pct(ch, 99), "max": int(ch.max()),
                       "le_20": float((ch <= 20).mean()), "le_50": float((ch <= 50).mean()),
                       "le_100": float((ch <= 100).mean()), "ge_1500": float((ch >= 1500).mean()),
                       "ge_3000": float((ch >= 3000).mean())},
            "words": {"median": float(np.median(wd)), "mean": float(wd.mean()), "p95": pct(wd, 95)},
            "tokens": {"median": float(np.median(tk)), "mean": float(tk.mean())}}

# ================================================== 3.1 message length
L = {}
L["epstein"] = length_stats(EP)
L["other"] = length_stats(OC)
L["mw_chars"] = mannwhitney([m["chars"] for m in EP], [m["chars"] for m in OC])
L["mw_words"] = mannwhitney([m["words"] for m in EP], [m["words"] for m in OC])
L["auc_chars"] = 0.5
from sklearn.metrics import roc_auc_score
v = np.array([m["chars"] for m in EP] + [m["chars"] for m in OC])
y = np.array([1] * len(EP) + [0] * len(OC))
a = roc_auc_score(y, v)
L["auc_chars"] = float(max(a, 1 - a))  # length as discriminator (EP shorter)
L["thread_boot_ep_median"] = cluster_bootstrap_rate(
    [m["thread_conv"] for m in EP], [m["chars"] for m in EP])
L["thread_boot_oc_median"] = cluster_bootstrap_rate(
    [m["thread_conv"] for m in OC], [m["chars"] for m in OC])
L["share_le50"] = prop_compare(sum(1 for m in EP if m["chars"] <= 50), len(EP),
                               sum(1 for m in OC if m["chars"] <= 50), len(OC))
L["share_le100"] = prop_compare(sum(1 for m in EP if m["chars"] <= 100), len(EP),
                                 sum(1 for m in OC if m["chars"] <= 100), len(OC))
L["share_ge1500"] = prop_compare(sum(1 for m in EP if m["chars"] >= 1500), len(EP),
                                  sum(1 for m in OC if m["chars"] >= 1500), len(OC))
L["share_le20"] = prop_compare(sum(1 for m in EP if m["chars"] <= 20), len(EP),
                                sum(1 for m in OC if m["chars"] <= 20), len(OC))
# era
L["era"] = {"jeeproject": length_stats([m for m in EP if m["account"] == "jeeproject"]),
            "jeevacation": length_stats([m for m in EP if m["account"] == "jeevacation"])}
# message type: origin own vs quoted_back (truncation check)
L["origin_split"] = {"own": length_stats([m for m in EP if m["origin"] == "own"]),
                     "quoted_back": length_stats([m for m in EP if m["origin"] == "quoted_back"])}
# length vs punctuation (within EP)
def spear(a, b):
    rho, p = sps.spearmanr(a, b)
    return {"rho": float(rho), "p": float(p)}
L["length_punct_corr_ep"] = {
    "chars_vs_commas": spear([m["chars"] for m in EP], [m["commas"] for m in EP]),
    "chars_vs_dc": spear([m["chars"] for m in EP], [m["double_comma_count"] for m in EP]),
    "chars_vs_dot2": spear([m["chars"] for m in EP], [m["dot2_exact"] for m in EP]),
}
# concentration by recipient
recv_map = {v: k for k, v in json.load(open("/home/z/my-project/work/sv2_recipient_map.json")).items()} \
    if False else {}
recv_counts = Counter()
for m in EP:
    if m["origin"] == "own":
        recv_counts[m["recv_email"].lower().strip() or m["recv_name"].lower()] += 1
rmap = {}
for i, (k, c) in enumerate(recv_counts.most_common()):
    rmap[k] = f"R{i+1:02d}"
short_by_recv = defaultdict(lambda: [0, 0])
for m in EP:
    if m["origin"] != "own":
        continue
    key = m["recv_email"].lower().strip() or m["recv_name"].lower()
    short_by_recv[key][0] += 1 if m["chars"] <= 50 else 0
    short_by_recv[key][1] += 1
L["le50_by_recipient"] = sorted(
    [{"recipient": rmap[k], "k": v[0], "n": v[1], "rate": v[0] / v[1]}
     for k, v in short_by_recv.items() if v[1] >= 30], key=lambda r: -r["rate"])[:10]
# per-year
ys = defaultdict(lambda: [0, 0])
for m in EP:
    if m.get("year"):
        ys[m["year"]][0] += 1 if m["chars"] <= 50 else 0
        ys[m["year"]][1] += 1
L["le50_by_year_ep"] = {str(y): {"k": v[0], "n": v[1], "rate": v[0] / v[1]} for y, v in sorted(ys.items()) if v[1] >= 5}
# paired correspondent control
def pair_analysis(min_each=15, top_n=12):
    ep_by = defaultdict(list)
    oc_by = defaultdict(list)
    for m in EP:
        if m["origin"] == "own":
            ep_by[m["recv_email"].lower().strip() or m["recv_name"].lower()].append(m["chars"])
    for m in OC:
        # OC author approximated by row receiver for pure-EP rows (documented limitation)
        if m["row_kind"] == "pure_epstein":
            oc_by[m["recv_email"].lower().strip() or m["recv_name"].lower()].append(m["chars"])
    pairs = []
    for k in ep_by:
        if len(ep_by[k]) >= min_each and len(oc_by.get(k, [])) >= min_each:
            pairs.append({"recipient": rmap.get(k, "?"),
                         "ep_n": len(ep_by[k]), "oc_n": len(oc_by[k]),
                         "ep_median": float(np.median(ep_by[k])),
                         "oc_median": float(np.median(oc_by[k])),
                         "ep_shorter": bool(np.median(ep_by[k]) < np.median(oc_by[k]))})
    pairs.sort(key=lambda p: -(p["ep_n"] + p["oc_n"]))
    shorter_count = sum(1 for p in pairs if p["ep_shorter"])
    return {"pairs": pairs[:top_n], "n_pairs": len(pairs),
            "pairs_where_epstein_median_shorter": shorter_count,
            "note": "OC author approximated by the row receiver on pure-Epstein rows (the quoted turn is that correspondent's earlier text); mixed-row OC blocks excluded because their author cannot be identified"}
L["paired_correspondent_control"] = pair_analysis()
R["length"] = L

# ================================================== 3.2 single-sentence messages
S = {}
for meth, key in (("A", "single_a"), ("B", "single_b"), ("C", "single_c")):
    S[f"single_rate_{meth}"] = prop_compare(sum(m[key] for m in EP), len(EP),
                                             sum(m[key] for m in OC), len(OC))
sc_ep = Counter(min(m["n_sents_a"], 4) if m["n_sents_a"] < 4 else "5+" for m in EP)
sc_oc = Counter(min(m["n_sents_a"], 4) if m["n_sents_a"] < 4 else "5+" for m in OC)
S["sentence_count_dist"] = {"ep": dict(sc_ep), "oc": dict(sc_oc)}
S["era"] = {
    "jeeproject": sum(m["single_a"] for m in EP if m["account"] == "jeeproject") / max(sum(1 for m in EP if m["account"] == "jeeproject"), 1),
    "jeevacation": sum(m["single_a"] for m in EP if m["account"] == "jeevacation") / max(sum(1 for m in EP if m["account"] == "jeevacation"), 1),
}
S["verbless_among_single_ep"] = (sum(1 for m in EP if m["single_a"] and m["verbless_short"]) /
                                 max(sum(m["single_a"] for m in EP), 1))
# relation sentence count <-> length
S["chars_by_sentcount"] = {
    "ep": {str(k): float(np.median([m["chars"] for m in EP if m["n_sents_a"] == k])) for k in (1, 2, 3) if sum(1 for m in EP if m["n_sents_a"] == k) > 5},
    "oc": {str(k): float(np.median([m["chars"] for m in OC if m["n_sents_a"] == k])) for k in (1, 2, 3) if sum(1 for m in OC if m["n_sents_a"] == k) > 5},
}
# agreement between methods
agree = sum(1 for m in EP if m["single_a"] == m["single_b"])
S["method_agreement_ep_A_B"] = agree / len(EP)
R["single_sentence"] = S

# ================================================== 3.3 sentence length & decomposition
D = {}
sl_ep = [l for m in EP for l in m["sent_lens"]]
sl_oc = [l for m in OC for l in m["sent_lens"]]
D["sentence_len_tokens"] = {
    "ep": {"n": len(sl_ep), "mean": float(np.mean(sl_ep)), "median": float(np.median(sl_ep)),
           "p25": pct(sl_ep, 25), "p75": pct(sl_ep, 75), "p95": pct(sl_ep, 95)},
    "oc": {"n": len(sl_oc), "mean": float(np.mean(sl_oc)), "median": float(np.median(sl_oc)),
           "p25": pct(sl_oc, 25), "p75": pct(sl_oc, 75), "p95": pct(sl_oc, 95)},
    "mw": mannwhitney(sl_ep, sl_oc)}
# the decomposition question: shorter sentences OR fewer sentences?
D["decomposition"] = {
    "ep_mean_chars_per_msg": float(np.mean([m["chars"] for m in EP])),
    "oc_mean_chars_per_msg": float(np.mean([m["chars"] for m in OC])),
    "ep_mean_sents_per_msg": float(np.mean([m["n_sents_a"] for m in EP])),
    "oc_mean_sents_per_msg": float(np.mean([m["n_sents_a"] for m in OC])),
    "ep_mean_chars_per_sent": float(np.mean([m["chars"] for m in EP]) / np.mean([m["n_sents_a"] for m in EP])),
    "oc_mean_chars_per_sent": float(np.mean([m["chars"] for m in OC]) / np.mean([m["n_sents_a"] for m in OC])),
    "ep_mean_tokens_per_sent": float(np.mean(sl_ep)),
    "oc_mean_tokens_per_sent": float(np.mean(sl_oc)),
    "ratio_sents_per_msg_oc_over_ep": float(np.mean([m["n_sents_a"] for m in OC]) / np.mean([m["n_sents_a"] for m in EP])),
    "ratio_tokens_per_sent_oc_over_ep": float(np.mean(sl_oc) / np.mean(sl_ep)),
}
# within multi-sentence messages only (is the sentence-length gap present there?)
multi_ep = [l for m in EP if m["n_sents_a"] >= 2 for l in m["sent_lens"]]
multi_oc = [l for m in OC if m["n_sents_a"] >= 2 for l in m["sent_lens"]]
D["sentence_len_within_multisent_messages"] = {
    "ep": {"n": len(multi_ep), "mean": float(np.mean(multi_ep)), "median": float(np.median(multi_ep))},
    "oc": {"n": len(multi_oc), "mean": float(np.mean(multi_oc)), "median": float(np.median(multi_oc))},
    "mw": mannwhitney(multi_ep, multi_oc)}
D["era_sentence_len"] = {
    "jeeproject": {"median": float(np.median([l for m in EP if m["account"] == "jeeproject" for l in m["sent_lens"]])),
                   "mean": float(np.mean([l for m in EP if m["account"] == "jeeproject" for l in m["sent_lens"]]))},
    "jeevacation": {"median": float(np.median([l for m in EP if m["account"] == "jeevacation" for l in m["sent_lens"]])),
                    "mean": float(np.mean([l for m in EP if m["account"] == "jeevacation" for l in m["sent_lens"]]))},
}
# sentence length by message length
for name, src in (("le50", lambda c: [l for m in c if m["chars"] <= 50 for l in m["sent_lens"]]),
                   ("gt150", lambda c: [l for m in c if m["chars"] > 150 for l in m["sent_lens"]])):
    D[f"sentlen_{name}"] = {"ep": {"n": len(src(EP)), "median": float(np.median(src(EP)))} if src(EP) else None,
                            "oc": {"n": len(src(OC)), "median": float(np.median(src(OC)))} if src(OC) else None}
R["sentence_length"] = D

# ================================================== 3.4 verbless fragments
V = {}
V["original_def"] = prop_compare(sum(m["verbless_short"] for m in EP), len(EP),
                                  sum(m["verbless_short"] for m in OC), len(OC))
V["extended_lexicon"] = prop_compare(sum(m["verbless_short_ext"] for m in EP), len(EP),
                                     sum(m["verbless_short_ext"] for m in OC), len(OC))
V["typology_ep"] = dict(Counter(m["verbless_type"] for m in EP if m["verbless_short"]))
V["typology_oc"] = dict(Counter(m["verbless_type"] for m in OC if m["verbless_short"]))
V["single_word_messages"] = prop_compare(sum(1 for m in EP if m["n_tokens"] <= 1), len(EP),
                                          sum(1 for m in OC if m["n_tokens"] <= 1), len(OC))
# length distribution of verbless messages
V["verbless_msg_len_ep"] = {"median": float(np.median([m["chars"] for m in EP if m["verbless_short"]])),
                            "le20_rate": float(np.mean([m["chars"] <= 20 for m in EP if m["verbless_short"]]))}
V["era"] = {
    "jeeproject": sum(m["verbless_short"] for m in EP if m["account"] == "jeeproject") / max(sum(1 for m in EP if m["account"] == "jeeproject"), 1),
    "jeevacation": sum(m["verbless_short"] for m in EP if m["account"] == "jeevacation") / max(sum(1 for m in EP if m["account"] == "jeevacation"), 1),
}
# most common tokens inside verbless fragments (aggregate; no text reproduced)
toks_in_verbless = Counter()
for m in EP:
    if m["verbless_short"]:
        for w in tokens(m["text"]):
            if w.lower() not in ("the", "a"):
                toks_in_verbless[w.lower()] += 1
V["top_tokens_ep"] = toks_in_verbless.most_common(25)
# false-positive check: how many verbless_orig messages would flip under extended lexicon
V["flip_orig_to_ext"] = sum(1 for m in EP if m["verbless_short"] and not m["verbless_short_ext"])
V["flip_oc"] = sum(1 for m in OC if m["verbless_short"] and not m["verbless_short_ext"])
R["verbless"] = V

# ================================================== 3.5 imperative openings
I = {}
I["original_def_per_sentence"] = prop_compare(sum(m["imperative_a"] for m in EP), sum(m["n_sents_a"] for m in EP),
                                              sum(m["imperative_a"] for m in OC), sum(m["n_sents_a"] for m in OC))
I["question_filtered_per_sentence"] = prop_compare(sum(m["imperative_a_qfilter"] for m in EP), sum(m["n_sents_a"] for m in EP),
                                                    sum(m["imperative_a_qfilter"] for m in OC), sum(m["n_sents_a"] for m in OC))
I["presence_per_message"] = prop_compare(sum(1 for m in EP if m["imperative_a"] > 0), len(EP),
                                         sum(1 for m in OC if m["imperative_a"] > 0), len(OC))
# top imperative verbs
iv = Counter()
for m in EP:
    for s in sentences_a(m["text"]):
        st = tokens(s)
        if st and st[0].lower() in {"call", "send", "get", "go", "let", "tell", "keep", "make", "take",
                                     "find", "check", "ask", "come", "put", "give", "look", "see",
                                     "want", "need", "set", "bring", "have", "be", "do", "say",
                                     "talk", "write", "read", "try", "think", "remember", "wait",
                                     "meet", "stop", "start", "confirm", "arrange", "book", "fly"}:
            iv[st[0].lower()] += 1
I["top_verbs_ep"] = iv.most_common(15)
iv_oc = Counter()
for m in OC:
    for s in sentences_a(m["text"]):
        st = tokens(s)
        if st and st[0].lower() in {"call", "send", "get", "go", "let", "tell", "keep", "make", "take",
                                     "find", "check", "ask", "come", "put", "give", "look", "see",
                                     "want", "need", "set", "bring", "have", "be", "do", "say",
                                     "talk", "write", "read", "try", "think", "remember", "wait",
                                     "meet", "stop", "start", "confirm", "arrange", "book", "fly"}:
            iv_oc[st[0].lower()] += 1
I["top_verbs_oc"] = iv_oc.most_common(15)
# first-sentence imperative position
first_imp = sum(1 for m in EP if sentences_a(m["text"]) and tokens(sentences_a(m["text"])[0]) and
                tokens(sentences_a(m["text"])[0])[0].lower() in {"call", "send", "get", "go", "let", "tell", "keep", "make", "take",
                    "find", "check", "ask", "come", "put", "give", "look", "see", "want", "need", "set",
                    "bring", "have", "be", "do", "say", "talk", "write", "read", "try", "think", "remember",
                    "wait", "meet", "stop", "start", "confirm", "arrange", "book", "fly"})
I["first_sentence_imperative_ep"] = first_imp
I["era"] = {
    "jeeproject": sum(m["imperative_a"] for m in EP if m["account"] == "jeeproject") / max(sum(m["n_sents_a"] for m in EP if m["account"] == "jeeproject"), 1),
    "jeevacation": sum(m["imperative_a"] for m in EP if m["account"] == "jeevacation") / max(sum(m["n_sents_a"] for m in EP if m["account"] == "jeevacation"), 1),
}
# short vs long messages
I["by_length"] = {
    "ep_le50_rate": sum(m["imperative_a"] for m in EP if m["chars"] <= 50) / max(sum(m["n_sents_a"] for m in EP if m["chars"] <= 50), 1),
    "ep_gt150_rate": sum(m["imperative_a"] for m in EP if m["chars"] > 150) / max(sum(m["n_sents_a"] for m in EP if m["chars"] > 150), 1),
}
R["imperative"] = I

# ================================================== 3.6 greetings
G = {}
G["presence"] = prop_compare(sum(m["greeting_start"] for m in EP), len(EP),
                             sum(m["greeting_start"] for m in OC), len(OC))
# greeting types in OC
gtypes = Counter()
for m in OC:
    if m["greeting_start"]:
        first = tokens(m["text"])[0].lower()
        gtypes[first if not first.startswith("good") else "good-<part>"] += 1
G["oc_greeting_types"] = dict(gtypes.most_common(10))
# reply-context control: subject begins with Re:/Fw: => inherited thread context
def reply_ctx(m):
    s = (m.get("subject") or "").strip().lower()
    return s.startswith("re:") or s.startswith("fw:") or s.startswith("fwd:")
ep_reply = [m for m in EP if reply_ctx(m)]
oc_reply = [m for m in OC if reply_ctx(m)]
G["reply_context_control"] = {
    "ep_reply_n": len(ep_reply), "oc_reply_n": len(oc_reply),
    "ep_greeting_rate_in_replies": (sum(m["greeting_start"] for m in ep_reply) / len(ep_reply)) if ep_reply else None,
    "oc_greeting_rate_in_replies": (sum(m["greeting_start"] for m in oc_reply) / len(oc_reply)) if oc_reply else None,
    "note": "messages whose subject line is an inherited Re:/Fw: thread subject",
    "ep_prop_in_replies": prop_compare(
        sum(m["greeting_start"] for m in ep_reply), len(ep_reply),
        sum(m["greeting_start"] for m in oc_reply), len(oc_reply)) if ep_reply and oc_reply else None,
}
ep_coined = [m for m in EP if not reply_ctx(m)]
oc_coined = [m for m in OC if not reply_ctx(m)]
G["new_context"] = {
    "ep_n": len(ep_coined), "oc_n": len(oc_coined),
    "ep_greeting_rate": (sum(m["greeting_start"] for m in ep_coined) / len(ep_coined)) if ep_coined else None,
    "oc_greeting_rate": (sum(m["greeting_start"] for m in oc_coined) / len(oc_coined)) if oc_coined else None,
    "note": "messages with a coined or empty subject (new-conversation context or unknown)",
}
G["era"] = {
    "jeeproject": sum(m["greeting_start"] for m in EP if m["account"] == "jeeproject") / max(sum(1 for m in EP if m["account"] == "jeeproject"), 1),
    "jeevacation": sum(m["greeting_start"] for m in EP if m["account"] == "jeevacation") / max(sum(1 for m in EP if m["account"] == "jeevacation"), 1),
}
# sign-offs
G["signoff"] = prop_compare(sum(m["signoff_end"] for m in EP), len(EP),
                            sum(m["signoff_end"] for m in OC), len(OC))
R["greeting"] = G

# ================================================== 3.7 remaining structural
Q = {}
Q["question_only"] = prop_compare(sum(m["question_only"] for m in EP), len(EP),
                                   sum(m["question_only"] for m in OC), len(OC))
Q["question_only_era"] = {
    "jeeproject": sum(m["question_only"] for m in EP if m["account"] == "jeeproject") / max(sum(1 for m in EP if m["account"] == "jeeproject"), 1),
    "jeevacation": sum(m["question_only"] for m in EP if m["account"] == "jeevacation") / max(sum(1 for m in EP if m["account"] == "jeevacation"), 1),
}
Q["please_presence"] = prop_compare(sum(1 for m in EP if m["please"] > 0), len(EP),
                                     sum(1 for m in OC if m["please"] > 0), len(OC))
Q["has_url"] = prop_compare(sum(1 for m in EP if m["has_url"]), len(EP),
                            sum(1 for m in OC if m["has_url"]), len(OC))
Q["no_terminal_punct"] = prop_compare(sum(m["no_terminal_punct"] for m in EP), len(EP),
                                       sum(m["no_terminal_punct"] for m in OC), len(OC))
R["other_structural"] = Q

# ================================================== manual-audit dumps
rng = np.random.default_rng(23)
def dump_path(name):
    return f"/home/z/my-project/work/{name}"

# --- segmentation audit sample: 20 EP + 20 OC stratified by length
seg_lines = []
def seg_sample(corp, label, n=20):
    idxs = np.arange(len(corp))
    short = [i for i in idxs if corp[i]["chars"] <= 60]
    mid = [i for i in idxs if 60 < corp[i]["chars"] <= 150]
    lng = [i for i in idxs if corp[i]["chars"] > 150]
    take = []
    for pool, cnt in ((short, 8), (mid, 6), (lng, 6)):
        sel = rng.choice(pool, size=min(cnt, len(pool)), replace=False)
        take += list(sel)
    return take
for label, corp in (("EP", EP), ("OC", OC)):
    for i in seg_sample(corp, label):
        m = corp[i]
        seg_lines.append(f"### {label} msg#{i} chars={m['chars']} sentsA={m['n_sents_a']} sentsB={m['n_sents_b']} sentsC={m['n_sents_c']}")
        seg_lines.append("TEXT: " + m["text"][:600].replace("\n", " <NL> "))
        seg_lines.append("SPLIT_A: " + " ||| ".join(s.replace("\n", " ") for s in sentences_a(m["text"])[:12]))
        seg_lines.append("")
open(dump_path("sv2_inspect_seg.txt"), "w", encoding="utf-8").write("\n".join(seg_lines))

# --- verbless audit sample: 30 EP verbless messages (original def)
vl_lines = []
verbless_idx = [i for i, m in enumerate(EP) if m["verbless_short"]]
sel_v = rng.choice(verbless_idx, size=min(30, len(verbless_idx)), replace=False)
for i in sorted(sel_v):
    m = EP[i]
    vl_lines.append(f"### EP msg#{i} extlexicon_verbless={m['verbless_short_ext']} type={m['verbless_type']} tokens={m['n_tokens']}")
    vl_lines.append("TEXT: " + m["text"][:300].replace("\n", " <NL> "))
    vl_lines.append("")
open(dump_path("sv2_inspect_verbless.txt"), "w", encoding="utf-8").write("\n".join(vl_lines))

# --- imperative audit sample: 30 EP imperative-flagged sentences
imp_lines = []
flagged = []
for i, m in enumerate(EP):
    for s in sentences_a(m["text"]):
        st = tokens(s)
        if st and st[0].lower() in {"call", "send", "get", "go", "let", "tell", "keep", "make", "take",
                                     "find", "check", "ask", "come", "put", "give", "look", "see",
                                     "want", "need", "set", "bring", "have", "be", "do", "say",
                                     "talk", "write", "read", "try", "think", "remember", "wait",
                                     "meet", "stop", "start", "confirm", "arrange", "book", "fly"}:
            flagged.append((i, s, st[0].lower(), s.rstrip().endswith("?")))
sel_i = rng.choice(len(flagged), size=min(30, len(flagged)), replace=False)
for j in sorted(sel_i):
    i, s, verb, is_q = flagged[j]
    imp_lines.append(f"### EP msg#{i} firstverb={verb} endsQ={is_q}")
    imp_lines.append("SENT: " + s[:300].replace("\n", " "))
    imp_lines.append("")
open(dump_path("sv2_inspect_imperative.txt"), "w", encoding="utf-8").write("\n".join(imp_lines))

json.dump(R, open("/home/z/my-project/work/sv2_structure.json", "w"), indent=1, ensure_ascii=False, default=float)
print("written work/sv2_structure.json")
print("length decomposition:", json.dumps(R["sentence_length"]["decomposition"], indent=1, default=float))
print("single:", {k: round(v["ep"]["rate"], 3) for k, v in R["single_sentence"].items() if k.startswith("single_rate")},
      {k: round(v["oc"]["rate"], 3) for k, v in R["single_sentence"].items() if k.startswith("single_rate")})
print("verbless orig:", round(R["verbless"]["original_def"]["ep"]["rate"], 3), round(R["verbless"]["original_def"]["oc"]["rate"], 3),
      "ext:", round(R["verbless"]["extended_lexicon"]["ep"]["rate"], 3), round(R["verbless"]["extended_lexicon"]["oc"]["rate"], 3))
print("greeting:", round(R["greeting"]["presence"]["ep"]["rate"], 4), round(R["greeting"]["presence"]["oc"]["rate"], 4))
