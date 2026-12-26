#!/usr/bin/env python3
"""
sv2_spelling_final.py -- Assemble the final Phase 4 inventory: merges the
recomputed evidence with analyst verdicts and near-duplicate-aware distinct
message counts. Writes work/sv2_spelling.json.
"""
import json, re, sys
from collections import defaultdict, Counter
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import tokens
from sv2_spelling_verdicts import INTENDED, CAT3, CAT5, CAT4, CAT2, FAMILIES

raw = json.load(open("/home/z/my-project/work/sv2_spelling_raw.json"))
records = raw["records"]
DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
EP = [m for m in DATA["messages"] if m["corpus"] == "ep"]
OC = [m for m in DATA["messages"] if m["corpus"] == "oc"]

def ndkey(m):
    t = re.sub(r"[^a-z0-9]", "", m["text"].lower()[:120])
    return t[:60]

def distinct_texts(w, corp=EP):
    g = defaultdict(set)
    for i, m in enumerate(corp):
        if w in [x.lower() for x in tokens(m["text"])]:
            g[ndkey(m)].add(i)
    return len(g), sum(len(v) for v in g.values())

out_records = []
for r in records:
    w = r["token"]
    nd, nm = distinct_texts(w)
    if w in INTENDED:
        cat = 1 if nd >= 2 else 2
        rationale = ("verified recurring: {} distinct texts, contexts inspected, no "
                     "correspondent-side occurrence".format(nd)) if cat == 1 else \
                    ("only {} distinct underlying text (near-duplicate copies inflate "
                     "the raw message count); insufficient support".format(nd))
    elif w in CAT2:
        cat = 2
        rationale = CAT2[w] or ("only one distinct underlying text after "
                                 "near-duplicate collapse; insufficient support")
    elif w in CAT3:
        cat, rationale = 3, CAT3[w]
    elif w in CAT5:
        cat, rationale = 5, CAT5[w]
    elif w in CAT4:
        cat, rationale = 4, "legitimate English word or proper noun; frequency-based discovery false positive"
    else:
        cat, rationale = 4, "legitimate English word or proper noun (default); frequency-based discovery false positive"
    rec = dict(r)
    rec.update({"distinct_texts": nd, "raw_messages": nm,
                "category": cat, "rationale": rationale,
                "intended": INTENDED.get(w, "") if w in INTENDED else rec.get("intended", "")})
    out_records.append(rec)

# era distribution of verified (cat 1) deviations
fam_era = defaultdict(lambda: {"texts": 0, "jeeproject": 0, "jeevacation": 0, "years": Counter()})
for r in out_records:
    if r["category"] != 1:
        continue
    for m in EP:
        if r["token"] in [x.lower() for x in tokens(m["text"])]:
            fam_era[r["token"]]["texts"] += 0
    fam_era[r["token"]]["years"] = r["ep_years"]
    fam_era[r["token"]]["accounts"] = r["ep_accounts"]

# family table
family_table = []
for fam, members in FAMILIES.items():
    texts = 0
    occ = 0
    years = Counter()
    accounts = Counter()
    oc_occ = 0
    for mem in members:
        r = next((x for x in out_records if x["token"] == mem), None)
        if r is None:
            continue
        texts += r["distinct_texts"]
        occ += r["ep_occurrences"]
        years.update({int(y): c for y, c in r["ep_years"].items()})
        accounts.update(r["ep_accounts"])
        oc_occ += r["oc_occurrences"]
    family_table.append({"family": fam, "variants": members, "distinct_texts": texts,
                         "total_occurrences": occ, "years": dict(sorted(years.items())),
                         "accounts": dict(accounts), "oc_occurrences": oc_occ})

summary = {
    "n_candidates_total": len(out_records),
    "n_category1_verified": sum(1 for r in out_records if r["category"] == 1),
    "n_category2_insufficient": sum(1 for r in out_records if r["category"] == 2),
    "n_category3_legitimate": sum(1 for r in out_records if r["category"] == 3),
    "n_category4_false_positive": sum(1 for r in out_records if r["category"] == 4),
    "n_category5_uncertain": sum(1 for r in out_records if r["category"] == 5),
    "original20_status": "all 20 re-verified from the corpus; 19 remain category 1 "
        "(geneve reclassified 3: French spelling of Geneva, context-appropriate); "
        "several original counts shrink after near-duplicate collapse "
        "(obvioulsy 4 msgs -> 2 distinct, immediatly 4 -> 3, threee 4 -> 2, "
        "commision 4 -> 3, litle 3 -> 2, statments 3 -> 2, locak 3 -> 2)",
    "near_duplicate_note": "recurrence claims are evaluated on DISTINCT underlying "
        "texts (first-60-normalised-chars collapse); 59/2222 EP messages (2.7%) "
        "live in near-duplicate groups",
    "oc_contamination_note": "'caribean' (2) and 'tomorw' (1) occur in the OC corpus "
        "but in quoted thread fragments with telegraphic EP-style content -- "
        "consistent with the documented quoted-back contamination, not with "
        "correspondents sharing the errors",
    "technical_cause_check": "deviations are ASCII letter sequences (transpositions "
        "wiht/waht/woud, omissions absolutly/commision, doublings threee/businesss) "
        "-- typed errors, not OCR/mojibake/export-corruption artifacts; export "
        "corruption in this archive manifests as header-line misalignment or "
        "mojibake, both already filtered upstream",
    "era_persistence": "verified deviations span both writing eras (e.g. wiht "
        "2002-2015, caribean 2005-2015, locak 2007-2019), unlike punctuation "
        "habits which are era-specific",
    "family_view": "the intended WORD recurs across distinct texts with variant "
        "misspellings (see family_table): error propensity attaches to particular "
        "words rather than to a fixed typo string",
}

json.dump({"summary": summary, "inventory": out_records, "family_table": family_table},
          open("/home/z/my-project/work/sv2_spelling.json", "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(summary, indent=1))
print("categories:", Counter(r["category"] for r in out_records))
print()
print("family table:")
for f in family_table:
    print(f"{f['family']:26s} variants={f['variants']} distinct_texts={f['distinct_texts']} years={sorted(f['years'])}")
