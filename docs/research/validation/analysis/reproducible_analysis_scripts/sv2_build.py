#!/usr/bin/env python3
"""
sv2_build.py -- Build the enriched validation dataset (Stage 2, Phase 1).

Steps:
 1. Load the reproduced parsed blocks (work/parsed_blocks.json, verified
    byte-identical to the original study output).
 2. Reconstruct the per-row metadata (receiver emails, subjects) from the raw
    CSV exactly as the original parser enumerated them.
 3. Extract the v2 feature record for every EP and OC prose message.
 4. Build two thread groupings:
      thread_row  = blocks sharing a CSV row (same exported snapshot)
      thread_conv = rows additionally merged by (subject stem, receiver-email
                    stem) when the subject stem is non-trivial (>=3 chars)
 5. Cross-check the shared features against the original study's published
    counts (a reproduction audit of the original measurement layer).
 6. Save work/sv2_dataset.json + work/sv2_dataset_audit.json
"""
import json, sys, re
from collections import Counter, defaultdict
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import (load_blocks, load_good_rows, prose, parse_date, tokens,
                        extract_features, subject_stem, name_stem, UnionFind)

OUT = "/home/z/my-project/work/sv2_dataset.json"
AUDIT = "/home/z/my-project/work/sv2_dataset_audit.json"

blocks = load_blocks()
good_rows = load_good_rows()
row_meta = {}
for i, r in enumerate(good_rows):
    row_meta[i] = {
        "subject": r[4].strip(),
        "recv_name": r[2].strip(),
        "recv_email": r[3].strip(),
        "sender_name": r[0].strip(),
        "sender_email": r[1].strip(),
        "date": r[6].strip(),
    }

EP, OC = [], []
for b in blocks:
    if not prose(b):
        continue
    if b["attribution"] == "epstein" and b["confidence"] == "certain":
        corp = "ep"
    elif b["attribution"] == "other" and b["confidence"] == "certain":
        corp = "oc"
    else:
        continue
    meta = row_meta.get(b["row"], {})
    rec = {
        "corpus": corp, "row": b["row"], "row_kind": b["row_kind"],
        "account": b["account"], "origin": b["origin"], "text": b["text"],
        "subject": b["subject"], "date": b["date"], "dateiso": parse_date(b["date"]),
        "recv_name": meta.get("recv_name", ""), "recv_email": meta.get("recv_email", ""),
        "has_url": b["had_url"],
    }
    rec.update(extract_features(b["text"]))
    (EP if corp == "ep" else OC).append(rec)

# ---------------- thread grouping ----------------
# row-level groups: blocks sharing a row belong to the same snapshot
row_groups = defaultdict(list)          # row -> [msg indices into ALL]
ALL = EP + OC
for i, m in enumerate(ALL):
    row_groups[m["row"]].append(i)

# conversation merging across rows
uf = UnionFind(len(good_rows))
merge_key = {}
for i, r in enumerate(good_rows):
    ss = subject_stem(r[4])
    re_stem = name_stem(r[3])
    if len(ss) >= 3 and len(re_stem) >= 3:
        merge_key.setdefault((ss, re_stem), []).append(i)
for key, rows in merge_key.items():
    first = rows[0]
    for other in rows[1:]:
        uf.union(first, other)

conv_of_row = {}
root_ctr = 0
root_ids = {}
for i in range(len(good_rows)):
    root = uf.find(i)
    if root not in root_ids:
        root_ids[root] = f"t{len(root_ids)+1:05d}"
    conv_of_row[i] = root_ids[root]

for i, m in enumerate(ALL):
    m["thread_row"] = f"r{m['row']:05d}"
    m["thread_conv"] = conv_of_row[m["row"]]

# ---------------- reproduction audit vs original published numbers ----------------
audit = {}
audit["n_ep"], audit["n_oc"] = len(EP), len(OC)
audit["ep_chars"] = sum(m["chars"] for m in EP)
audit["ep_words"] = sum(m["words"] for m in EP)
audit["ep_tokens"] = sum(m["n_tokens"] for m in EP)
audit["oc_tokens"] = sum(m["n_tokens"] for m in OC)
audit["ep_jeeproject"] = sum(1 for m in EP if m["account"] == "jeeproject")
audit["ep_jeevacation"] = sum(1 for m in EP if m["account"] == "jeevacation")
# shared features recomputed with the v2 extractor (should equal the original):
def k_ep(key): return sum(m[key] for m in EP)
def k_oc(key): return sum(m[key] for m in OC)
checks = {
    "msg_initial_lowercase": "msg_initial_lower",
    "double_comma": "double_comma",
    "double_period": "double_period",
    "ellipsis": "ellipsis",
    "ellipsis_4plus": "ellipsis_4plus",
    "question_only": "question_only",
    "verbless_fragment": "verbless_short",
    "greeting_start": "greeting_start",
    "signoff_end": "signoff_end",
    "no_terminal_punct": "no_terminal_punct",
    "commas_total": "commas",
    "space_before_comma_total": "space_before_comma",
    "exclaims_total": "exclaims",
    "please_total": "please",
    "allcaps_total": "allcaps_words",
    "contr_plain_total": "contr_plain_total",
    "contr_apo_total": "contr_apo_total",
    "sent_initial_lower_total": "sent_lower_a",
    "sent_total": "n_sents_a",
    "i_lower": "i_lowercase",
    "i_tokens": "i_tokens",
    "first_person": "first_person",
}
audit["reproduction"] = {name: {"ep": k_ep(fk), "oc": k_oc(fk)} for name, fk in checks.items()}
# original published values (corpus_report / feature_confidence_report / features.json)
orig_feat = json.load(open("/home/z/my-project/work/orig_backup/features.json"))
audit["original_features_json"] = {k: {"ep": v["epstein"]["k"], "oc": v["comparison"]["k"]}
                                   for k, v in orig_feat.items() if not k.startswith("_") and "epstein" in v and "comparison" in v}

# era split by date (for OC; EP can also be checked against account)
for m in ALL:
    yr = int(m["dateiso"][:4]) if m["dateiso"] else None
    m["year"] = yr
    m["era"] = ("early" if (yr is not None and yr <= 2008) else
                "late" if (yr is not None and yr >= 2013) else "gap")

# thread statistics
audit["thread_stats"] = {
    "rows_with_messages": len(row_groups),
    "conv_threads_total": len(set(conv_of_row[i] for i in range(len(good_rows)))),
    "conv_threads_with_messages": len(set(m["thread_conv"] for m in ALL)),
    "ep_msgs_in_multimsg_threads": sum(1 for m in EP
                                       if sum(1 for x in ALL if x["thread_conv"] == m["thread_conv"]) > 1),
    "subject_merge_keys": len(merge_key),
    "era_early_ep": sum(1 for m in EP if m["era"] == "early"),
    "era_late_ep": sum(1 for m in EP if m["era"] == "late"),
    "era_early_oc": sum(1 for m in OC if m["era"] == "early"),
    "era_late_oc": sum(1 for m in OC if m["era"] == "late"),
    "era_gap_oc": sum(1 for m in OC if m["era"] == "gap"),
    "era_gap_ep": sum(1 for m in EP if m["era"] == "gap"),
    "ep_quoted_back": sum(1 for m in EP if m["origin"] == "quoted_back"),
    "ep_own": sum(1 for m in EP if m["origin"] == "own"),
}

json.dump({"messages": [{k: v for k, v in m.items() if k != "sent_lens_a"} for m in ALL],
           "sent_lens_a": {i: m["sent_lens_a"] for i, m in enumerate(ALL)}},
          open(OUT, "w"), ensure_ascii=False)
json.dump(audit, open(AUDIT, "w"), indent=2, ensure_ascii=False)
print(json.dumps(audit, indent=2, ensure_ascii=False))
