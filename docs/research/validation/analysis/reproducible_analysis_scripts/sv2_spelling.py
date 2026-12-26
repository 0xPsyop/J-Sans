#!/usr/bin/env python3
"""
sv2_spelling.py -- Phase 4: independent validation of recurring spelling
deviations.

Steps:
 1. Re-verify the 20 reported deviations from the original study.
 2. Re-examine ALL 103 auto-candidates shipped in discovered_patterns.csv.
 3. Run an independent candidate discovery (Damerau distance + typo
    signatures against the joint-corpus vocabulary) to catch candidates the
    original's top-N cutoff missed.
 4. Dump every candidate's corpus contexts for analyst inspection.
 5. Merge analyst verdicts (sv2_spelling_verdicts.py) into a 5-way
    classification: 1 verified recurring deviation / 2 possible but
    insufficiently supported / 3 legitimate alternative or context-dependent /
    4 false positive / 5 uncertain.

Writes work/sv2_spelling.json and work/sv2_inspect_spelling.txt.
"""
import json, sys, re, csv
from collections import Counter, defaultdict
sys.path.insert(0, "/home/z/my-project/scripts")
from sv2_common import tokens

DATA = json.load(open("/home/z/my-project/work/sv2_dataset.json"))
EP = [m for m in DATA["messages"] if m["corpus"] == "ep"]
OC = [m for m in DATA["messages"] if m["corpus"] == "oc"]

def damerau(a, b, cap=2):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    la, lb = len(a), len(b)
    d = [[0] * (lb + 1) for _ in range(la + 1)]
    for i in range(la + 1):
        d[i][0] = i
    for j in range(lb + 1):
        d[0][j] = j
    for i in range(1, la + 1):
        row_min = 10**9
        for j in range(1, lb + 1):
            cost = 0 if a[i-1] == b[j-1] else 1
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + cost)
            if i > 1 and j > 1 and a[i-1] == b[j-2] and a[i-2] == b[j-1]:
                d[i][j] = min(d[i][j], d[i-2][j-2] + 1)
            row_min = min(row_min, d[i][j])
        if row_min > cap:
            return cap + 1
    return d[la][lb]

# ---- corpus vocabulary
def corpus_token_stats(corp):
    total, msgs = Counter(), Counter()
    for m in corp:
        c = Counter(w.lower() for w in tokens(m["text"]))
        for w, k in c.items():
            total[w] += k
            msgs[w] += 1
    return total, msgs
ep_tot, ep_msgs = corpus_token_stats(EP)
oc_tot, oc_msgs = corpus_token_stats(OC)
joint = ep_tot + oc_tot

# ---- candidate universe
reported20 = ["wiht", "caribean", "tomorw", "immediatly", "obvioulsy", "excercise",
              "availble", "absolutly", "commision", "threee", "addtion", "statments",
              "attorny", "waht", "litle", "geneve", "locak", "tomor", "prostituion", "persoal"]
csv_auto = []
for r in csv.DictReader(open("/home/z/my-project/download/epstein-stylometry/analysis/discovered_patterns.csv")):
    if r["type"] == "auto_candidate_misspelling":
        t = r["pattern_id"]
        for pfx in ("misspellcand_", "misspelling_"):
            if t.startswith(pfx):
                t = t[len(pfx):]
        csv_auto.append(t)

# independent discovery
STOPISH = set("the and that this with from have will would could should about "
              "there their where which while when what whose".split())
discovered = []
for w, msgs_n in ep_msgs.items():
    if msgs_n < 2 or w in oc_tot or len(w) < 4 or "'" in w or w in STOPISH:
        continue
    c = ep_tot[w]
    best = None
    for v, vc in joint.items():
        if v == w or len(v) < 4 or abs(len(v) - len(w)) > 2 or v[0] != w[0]:
            continue
        if vc < max(8, 4 * c):
            continue
        dd = damerau(w, v, 2)
        if dd <= 2 and (best is None or joint[best] < vc):
            best = v
    if best is not None:
        discovered.append((w, best))
disc_map = {w: v for w, v in discovered}

candidates = sorted(set(reported20) | set(csv_auto) | set(disc_map.keys()))

# ---- per-candidate evidence + context dump
INTENDED = {"wiht": "with", "caribean": "caribbean", "tomorw": "tomorrow",
            "immediatly": "immediately", "obvioulsy": "obviously", "excercise": "exercise",
            "availble": "available", "absolutly": "absolutely", "commision": "commission",
            "threee": "three", "addtion": "addition", "statments": "statements",
            "attorny": "attorney", "waht": "what", "litle": "little", "geneve": "geneva",
            "locak": "local", "tomor": "tomorrow", "prostituion": "prostitution",
            "persoal": "personal"}
INTENDED.update({w: disc_map.get(w, "") for w in disc_map})
INTENDED.update({
    "shouold": "should", "consistant": "consistent", "cirumstances": "circumstances",
    "posession": "possession", "previouly": "previously", "investigatin": "investigating",
    "statment": "statement", "comparision": "comparison", "knowldge": "knowledge",
    "damamge": "damage", "acording": "according", "recieving": "receiving",
    "prostittion": "prostitution", "solication": "solicitation", "solitciation": "solicitation",
    "ususally": "usually", "gilrs": "girls", "retunred": "returned", "multiplie": "multiply",
    "girlfiedn": "girlfriend", "confiremed": "confirmed", "bankrupty": "bankruptcy",
    "andd": "and", "justifiy": "justify", "captial": "capital", "goin": "going",
    "woth": "worth", "bough": "bought", "electrrical": "electrical", "docl": "?",
    "phain": "?", "pulty": "?", "plese": "please", "apartmetn": "apartment",
    "taekn": "taken", "mision": "mission", "hierarhcy": "hierarchy",
})

def evidence(w):
    rows = []
    years = Counter()
    accts = Counter()
    for m in EP:
        tl = [x.lower() for x in tokens(m["text"])]
        if w in tl:
            rows.append((m["_i"] if "_i" in m else None, m.get("year"), m.get("account"), m["text"]))
            years[m.get("year")] += 1
            accts[m.get("account")] += 1
    return rows, years, accts

def context_of(m_text, w):
    tl = tokens(m_text)
    out = []
    for j, x in enumerate(tl):
        if x.lower() == w:
            out.append(" ".join(tl[max(0, j-4):j+5]))
    return out

records = []
dump = []
for w in candidates:
    rows, years, accts = evidence(w)
    oc_n = oc_tot.get(w, 0)
    oc_m = oc_msgs.get(w, 0)
    rec = {"token": w, "intended": INTENDED.get(w, disc_map.get(w, "")),
           "ep_occurrences": ep_tot.get(w, 0), "ep_messages": ep_msgs.get(w, 0),
           "oc_occurrences": oc_n, "oc_messages": oc_m,
           "ep_years": dict(years), "ep_accounts": dict(accts),
           "edit_distance": damerau(w, INTENDED.get(w, "")) if INTENDED.get(w) else None}
    records.append(rec)
    if ep_msgs.get(w, 0) >= 2:
        dump.append(f"#### {w} (intended={INTENDED.get(w,'?')}) ep={ep_tot.get(w,0)} in {ep_msgs.get(w,0)} msgs | oc={oc_n}")
        seen = 0
        for mi, yr, acct, txt in rows[:6]:
            for ctx in context_of(txt, w)[:2]:
                dump.append(f"  [{yr}|{acct}] {ctx}")
                seen += 1
        dump.append("")

open("/home/z/my-project/work/sv2_inspect_spelling.txt", "w", encoding="utf-8").write("\n".join(dump))
json.dump({"records": records, "n_candidates": len(candidates),
           "original_20": reported20, "csv_auto": csv_auto,
           "independent_discovery": {w: disc_map[w] for w in sorted(disc_map)}},
          open("/home/z/my-project/work/sv2_spelling_raw.json", "w"), indent=1, ensure_ascii=False)
print("candidates:", len(candidates), "| reported20:", len(reported20), "| csv_auto:", len(csv_auto),
      "| independent:", len(disc_map))
print("dump lines:", len(dump))
# show which of the original 20 reverify
for w in reported20:
    r = [x for x in records if x["token"] == w][0]
    print(f"{w:14s} ep {r['ep_occurrences']:2d} in {r['ep_messages']:2d} msgs | oc {r['oc_occurrences']:2d} | years {sorted(r['ep_years'])}")
