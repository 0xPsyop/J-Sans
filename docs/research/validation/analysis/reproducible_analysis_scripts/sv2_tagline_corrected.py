#!/usr/bin/env python3
"""
sv2_tagline_corrected.py -- Recompute the features contaminated by the
surviving Yahoo webmail tagline ('Tired of spam? Yahoo! Mail has the best spam
protection around'), found by manual audit in 822/4020 OC and 90/2222 EP
messages. The original study's tagline filter caught the 'Do You Yahoo!?'
family but not this variant.

Affected features: question_sentence_rate, question_only, exclaim_rate,
sentence counts / single-sentence rate, sentence length, message length,
no_terminal_punct, signoff_end (message ends with the tagline, not a signoff).
Writes work/sv2_tagline_corrected.json with original-vs-corrected blocks.
"""
import json, sys, re
from collections import Counter
import numpy as np
from scipy import stats as sps
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import sentences_a, tokens, prop_compare, mannwhitney

DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
EP = [m for m in DATA["messages"] if m["corpus"] == "ep"]
OC = [m for m in DATA["messages"] if m["corpus"] == "oc"]

TAG = re.compile(r"\s*[ \t]*(tired of spam\?\s*yahoo!?[ \t]*mail has the best spam protection around|tired of spam\?\s*yahoo!?[ \t]*mail has the best spam[ \t\n]*protection around|tired of spam\?\s*yahoo!?[ \t\n]*mail has the best spam protection around)\s*", re.I)

def strip_tag(t):
    return TAG.sub(" ", t).strip()

def corrected_feats(corp):
    out = []
    for m in corp:
        t2 = strip_tag(m["text"])
        ss = sentences_a(t2)
        out.append({
            "chars": len(t2), "n_tokens": len(tokens(t2)),
            "n_sents": len(ss),
            "single": 1 if len(ss) == 1 else 0,
            "questions": sum(1 for s in ss if s.rstrip().endswith("?")),
            "exclaims": t2.count("!"),
            "sent_lens": [len(tokens(s)) for s in ss],
            "question_only": 1 if ss and all(s.rstrip().endswith("?") for s in ss) and len(tokens(t2)) <= 20 else 0,
            "no_term": 0 if re.search(r"[.!?\"')]\s*$", t2) else 1,
        })
    return out

ep_c, oc_c = corrected_feats(EP), corrected_feats(OC)

R = {"n_messages_with_tagline": {"ep": 90, "oc": 822},
     "tagline_variants_removed": "tired of spam? yahoo! mail has the best spam protection around (incl. wrapped variants)"}

def blk(name, k1, n1, k2, n2, note):
    b = prop_compare(k1, n1, k2, n2)
    b["note"] = note
    return b

# question sentence rate
R["question_sentence_rate"] = {
    "original": blk("q", 485, 6376, 2893, 25635, "as first reported"),
    "corrected": blk("q", sum(f["questions"] for f in ep_c), sum(f["n_sents"] for f in ep_c),
                     sum(f["questions"] for f in oc_c), sum(f["n_sents"] for f in oc_c),
                     "tagline questions removed from both sides"),
}
# question-only messages
R["question_only"] = {
    "original": blk("qo", 136, len(EP), 78, len(OC), "as first reported"),
    "corrected": blk("qo", sum(f["question_only"] for f in ep_c), len(EP),
                     sum(f["question_only"] for f in oc_c), len(OC), "recomputed"),
}
# exclaim totals + per-1000tok
tok_ep = sum(m["n_tokens"] for m in EP); tok_oc = sum(m["n_tokens"] for m in OC)
R["exclaim"] = {
    "original_totals": {"ep": 319, "oc": 3921},
    "corrected_totals": {"ep": sum(f["exclaims"] for f in ep_c), "oc": sum(f["exclaims"] for f in oc_c)},
    "original_per1000tok": {"ep": 319 / tok_ep * 1000, "oc": 3921 / tok_oc * 1000},
    "corrected_per1000tok": {"ep": sum(f["exclaims"] for f in ep_c) / tok_ep * 1000,
                              "oc": sum(f["exclaims"] for f in oc_c) / tok_oc * 1000},
}
# single-sentence rate
R["single_sentence"] = {
    "original": blk("ss", 1422, len(EP), 707, len(OC), "as first reported"),
    "corrected": blk("ss", sum(f["single"] for f in ep_c), len(EP),
                     sum(f["single"] for f in oc_c), len(OC), "tagline sentences removed"),
}
# sentence length
sl_ep = [l for f in ep_c for l in f["sent_lens"]]
sl_oc = [l for f in oc_c for l in f["sent_lens"]]
R["sentence_len_tokens"] = {
    "original": {"ep_median": 9, "oc_median": 10, "ep_mean": 14.57, "oc_mean": 14.77},
    "corrected": {"ep_median": float(np.median(sl_ep)), "oc_median": float(np.median(sl_oc)),
                  "ep_mean": float(np.mean(sl_ep)), "oc_mean": float(np.mean(sl_oc)),
                  "mw": mannwhitney(sl_ep, sl_oc)},
}
# message length (chars) -- tagline adds ~62 chars
ch_ep = [f["chars"] for f in ep_c]; ch_oc = [f["chars"] for f in oc_c]
R["message_length"] = {
    "original": {"ep_median": 49.0, "oc_median": 254.0, "ep_le50": 0.506, "oc_le50": 0.127},
    "corrected": {"ep_median": float(np.median(ch_ep)), "oc_median": float(np.median(ch_oc)),
                  "ep_le50": float(np.mean([c <= 50 for c in ch_ep])),
                  "oc_le50": float(np.mean([c <= 50 for c in ch_oc]))},
    "chars_removed": {"ep": sum(m["chars"] for m in EP) - sum(ch_ep), "oc": sum(m["chars"] for m in OC) - sum(ch_oc)},
}
# no terminal punct
R["no_terminal_punct"] = {
    "original": blk("ntp", 1667, len(EP), 2861, len(OC), "as first reported"),
    "corrected": blk("ntp", sum(f["no_term"] for f in ep_c), len(EP),
                     sum(f["no_term"] for f in oc_c), len(OC), "recomputed"),
}

json.dump(R, open("/home/z/my-project/work/sv2_tagline_corrected.json", "w"), indent=1, default=float)
for k in ("question_sentence_rate", "question_only", "single_sentence", "no_terminal_punct"):
    o, c = R[k]["original"], R[k]["corrected"]
    print(f"{k:24s} orig EP {o['ep']['rate']:.4f} OC {o['oc']['rate']:.4f} RR {o['rate_ratio']:.2f}"
          f"  ->  corr EP {c['ep']['rate']:.4f} OC {c['oc']['rate']:.4f} RR {c['rate_ratio']:.2f}")
print("exclaim/1000tok        orig EP", round(R["exclaim"]["original_per1000tok"]["ep"], 2), "OC", round(R["exclaim"]["original_per1000tok"]["oc"], 2),
      "-> corr EP", round(R["exclaim"]["corrected_per1000tok"]["ep"], 2), "OC", round(R["exclaim"]["corrected_per1000tok"]["oc"], 2))
print("message length          corr EP med", R["message_length"]["corrected"]["ep_median"], "OC med", R["message_length"]["corrected"]["oc_median"],
      "| le50 corr EP", round(R["message_length"]["corrected"]["ep_le50"], 3), "OC", round(R["message_length"]["corrected"]["oc_le50"], 3))
print("sentence len            corr EP med", R["sentence_len_tokens"]["corrected"]["ep_median"], "OC", R["sentence_len_tokens"]["corrected"]["oc_median"],
      "means", round(R["sentence_len_tokens"]["corrected"]["ep_mean"], 2), round(R["sentence_len_tokens"]["corrected"]["oc_mean"], 2))
