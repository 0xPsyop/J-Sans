#!/usr/bin/env python3
"""
sv2_common.py -- Shared library for the second-stage stylometric validation study.

Reimplements the original feature definitions (from the first study's
features.py / stylometry_lib.py) 1:1 for comparability, and extends them with
the fine-grained measures required by the validation protocol (per-message
counts, positions, segmentation variants, corrected detectors, era/thread keys).

Conventions preserved from the original study:
  * token   = [A-Za-z]+(?:'[A-Za-z]+)?   (letters only; digits not tokens)
  * message = a deduplicated, conservatively attributed prose block
  * EP      = epstein/certain prose blocks (2,222 expected)
  * OC      = other/certain prose blocks  (4,020 expected; internal baseline)
Statistics helpers: Wilson CI, Fisher exact, Katz rate-ratio CI, Cohen's h,
Mann-Whitney U + rank-biserial, BH-FDR, cluster (thread-aware) bootstrap.
"""
import json, math, re, csv, hashlib
from collections import Counter, defaultdict
from datetime import datetime
from scipy import stats as sps

# ---------------------------------------------------------------- corpora
BLOCKS_PATH = "/home/z/my-project/work/parsed_blocks.json"
CSV_PATH = "/home/z/my-project/upload/jmail_archive_sent.csv"

def load_blocks():
    return json.load(open(BLOCKS_PATH))

def prose(b):
    """Original prose filter (identical to first study)."""
    return (len(b["text"].strip()) > 3 and not b["article"]
            and not b["quote_pasted"])

def load_corpora():
    blocks = load_blocks()
    EP = [b for b in blocks if b["attribution"] == "epstein" and b["confidence"] == "certain" and prose(b)]
    OC = [b for b in blocks if b["attribution"] == "other" and b["confidence"] == "certain" and prose(b)]
    return EP, OC

# ------------------------------------------------------- row reconstruction
# parse_corpus.py enumerated good_rows; block["row"] indexes that list.
# We rebuild good_rows identically to recover per-row receiver emails etc.
ARTIFACT_SENDER = re.compile(r"^\s*(-----|subject\s*:|to\s*:|from\s*:|date\s*:|sent\s*:|fw\s*:|fwd\s*:)", re.I)

def load_good_rows():
    rows = []
    with open(CSV_PATH, newline="", encoding="utf-8", errors="replace") as f:
        rdr = csv.reader(f)
        next(rdr)
        for r in rdr:
            if not any(c.strip() for c in r):
                continue
            if not r[5].strip():
                continue
            if not r[0].strip() or ARTIFACT_SENDER.match(r[0]):
                continue
            rows.append(r[:8])
    return rows

# ------------------------------------------------------------------- dates
DATE_RE = re.compile(r"([A-Z][a-z]{2} \d{1,2}, \d{4})")
def parse_date(s):
    m = DATE_RE.search(s or "")
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%b %d, %Y").date().isoformat()
    except ValueError:
        return None

# ------------------------------------------------------------- tokenisation
TOKEN = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
def tokens(t):
    return TOKEN.findall(t)

# -------------------------------------------------- sentence segmentation
# A: original study definition
SENT_SPLIT_A = re.compile(r"(?<=[.!?])\s+(?=[A-Za-z\"'(])")
# B: punctuation-run consuming (a run of .!?+ incl. mixed ..!? is ONE boundary)
SENT_SPLIT_B = re.compile(r"[.!?][.!?]*\s+")
# C: newline-sensitive (any newline after terminal punct also splits;
#    single newline alone also splits, matching email line-per-thought style)
def sentences_a(text):
    parts = [p.strip() for p in SENT_SPLIT_A.split(text) if p.strip()]
    return parts if parts else ([text.strip()] if text.strip() else [])
def sentences_b(text):
    parts = [p.strip() for p in SENT_SPLIT_B.split(text) if p.strip()]
    return parts if parts else ([text.strip()] if text.strip() else [])
def sentences_c(text):
    # split after terminal punctuation (with following space(s)/newline(s)),
    # and also on newlines
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    parts = [p.strip() for p in parts if p.strip()]
    return parts if parts else ([text.strip()] if text.strip() else [])

SEG_METHODS = {"A": sentences_a, "B": sentences_b, "C": sentences_c}

# ------------------------------------------------------------ lexicons
# Original imperative set (kept verbatim for comparability)
IMPERATIVES = {"call", "send", "get", "go", "let", "tell", "keep", "make", "take",
               "find", "check", "ask", "come", "put", "give", "look", "see",
               "want", "need", "set", "bring", "have", "be", "do", "say",
               "talk", "write", "read", "try", "think", "remember", "wait",
               "meet", "stop", "start", "confirm", "arrange", "book", "fly"}
# Original verb set (for the verbless_fragment definition)
VERBS_ORIG = IMPERATIVES | {"is", "are", "was", "were", "am", "been", "being", "has",
                            "have", "had", "will", "would", "can", "could", "should",
                            "may", "might", "did", "does", "know", "like", "went",
                            "coming", "going", "said", "says", "tell", "wants",
                            "needs", "works", "happened", "means", "call", "send"}
# Extended verb lexicon: superset of VERBS_ORIG with common verb lemmas in all
# inflections (used for the corrected verbless measure).
VERBS_EXT = VERBS_ORIG | {
    "be", "being", "been", "am", "is", "are", "was", "were",
    "do", "does", "did", "doing", "done",
    "have", "has", "had", "having",
    "get", "gets", "got", "getting", "gotten",
    "go", "goes", "went", "going", "gone",
    "come", "comes", "came", "coming",
    "make", "makes", "made", "making",
    "take", "takes", "took", "taken", "taking",
    "see", "sees", "saw", "seen", "seeing",
    "know", "knows", "knew", "known", "knowing",
    "want", "wants", "wanted", "wanting",
    "need", "needs", "needed", "needing",
    "say", "says", "said", "saying",
    "tell", "tells", "told", "telling",
    "think", "thinks", "thought", "thinking",
    "feel", "feels", "felt", "feeling",
    "find", "finds", "found", "finding",
    "give", "gives", "gave", "given", "giving",
    "look", "looks", "looked", "looking",
    "seem", "seems", "seemed", "seeming",
    "appear", "appears", "appeared", "appearing",
    "sound", "sounds", "sounded",
    "let", "lets", "letting", "put", "puts", "putting",
    "keep", "keeps", "kept", "keeping",
    "work", "works", "worked", "working",
    "run", "runs", "ran", "running",
    "walk", "walks", "walked", "walking",
    "talk", "talks", "talked", "talking",
    "speak", "speaks", "spoke", "spoken", "speaking",
    "hear", "hears", "heard",
    "believe", "believes", "believed", "believing",
    "hope", "hopes", "hoped", "hoping",
    "wish", "wishes", "wished",
    "mean", "means", "meant", "meaning",
    "happen", "happens", "happened", "happening",
    "arrive", "arrives", "arrived", "arriving",
    "leave", "leaves", "left", "leaving",
    "stay", "stays", "stayed", "staying",
    "live", "lives", "lived", "living",
    "move", "moves", "moved", "moving",
    "start", "starts", "started", "starting",
    "stop", "stops", "stopped", "stopping",
    "finish", "finishes", "finished", "finishing",
    "begin", "begins", "began", "begun", "beginning",
    "try", "tries", "tried", "trying",
    "remember", "remembers", "remembered",
    "forget", "forgets", "forgot", "forgotten",
    "understand", "understands", "understood",
    "agree", "agrees", "agreed", "agreeing",
    "decide", "decides", "decided",
    "expect", "expects", "expected",
    "remain", "remains", "remained",
    "become", "becomes", "became",
    "turn", "turns", "turned", "turning",
    "change", "changes", "changed", "changing",
    "bring", "brings", "brought",
    "check", "checks", "checked", "checking",
    "confirm", "confirms", "confirmed",
    "arrange", "arranges", "arranged",
    "book", "books", "booked", "booking",
    "read", "reads", "reading",
    "write", "writes", "wrote", "written", "writing",
    "fly", "flies", "flew", "flown", "flying",
    "drive", "drives", "drove", "driving",
    "pay", "pays", "paid", "paying",
    "buy", "buys", "bought", "buying",
    "sell", "sells", "sold", "selling",
    "sit", "sits", "sat", "sitting",
    "stand", "stands", "stood", "standing",
    "wait", "waits", "waited", "waiting",
    "meet", "meets", "met", "meeting",
    "love", "loves", "loved", "loving",
    "like", "likes", "liked", "liking",
    "hate", "hates", "hated",
    "prefer", "prefers", "preferred",
    "apologize", "apologizes", "apologized",
    "respond", "responds", "responded", "responding",
    "suggest", "suggests", "suggested",
    "recommend", "recommends", "recommended",
    "explain", "explains", "explained",
    "discuss", "discusses", "discussed",
    "mention", "mentions", "mentioned",
    "note", "notes", "noted",
    "remind", "reminds", "reminded",
    "wonder", "wonders", "wondered",
    "guess", "guesses", "guessed",
    "suppose", "supposes", "supposed",
    "imagine", "imagines", "imagined",
    "consider", "considers", "considered",
    "accept", "accepts", "accepted",
    "refuse", "refuses", "refused",
    "deny", "denies", "denied",
    "admit", "admits", "admitted",
    "avoid", "avoids", "avoided",
    "allow", "allows", "allowed",
    "help", "helps", "helped", "helping",
    "show", "shows", "showed", "shown", "showing",
    "follow", "follows", "followed",
    "pick", "picks", "picked",
    "choose", "chooses", "chose", "chosen",
    "win", "wins", "won",
    "lose", "loses", "lost",
    "miss", "misses", "missed",
    "catch", "catches", "caught",
    "cut", "cuts", "cutting",
    "hold", "holds", "held", "holding",
    "call", "calls", "called", "calling",
    "send", "sends", "sent", "sending",
    "ask", "asks", "asked", "asking",
    "set", "sets", "setting",
    "sleep", "sleeps", "slept",
    "wake", "wakes", "woke",
    "fall", "falls", "fell", "falling",
    "eat", "eats", "ate", "eating",
    "wear", "wears", "wore", "worn",
    "hit", "hits", "hitting",
    "jump", "jumps", "jumped",
    "spend", "spends", "spent",
    "wear", "wears",
    "went", "gone",
    "am", "is", "are", "was", "were", "be", "been", "being",
}

# contraction inventory (original key set, kept verbatim)
CONTRACTIONS = {
    "dont": "don't", "cant": "can't", "wont": "won't", "isnt": "isn't",
    "doesnt": "doesn't", "didnt": "didn't", "wasnt": "wasn't",
    "arent": "aren't", "werent": "weren't", "couldnt": "couldn't",
    "wouldnt": "wouldn't", "shouldnt": "shouldn't", "havent": "haven't",
    "hasnt": "hasn't", "hadnt": "hadn't", "im": "i'm", "ive": "i've",
    "ill": "i'll", "id": "i'd", "youre": "you're", "youve": "you've",
    "youll": "you'll", "theyre": "they're", "weve": "we've", "wll": "we'll",
    "hes": "he's", "shes": "she's", "thats": "that's", "whats": "what's",
    "lets": "let's", "theres": "there's",
}
# plain forms that are also legitimate standalone English words -- an
# occurrence is only a contraction candidate after contextual verification
AMBIGUOUS_PLAIN = {"ill", "id", "cant", "wont", "shed", "hell", "shell", "wed"}
# forms NOT in the original inventory at all (never counted as contractions):
#   its / were / well / youre-homographs etc.  ('its' possessive, 'were' past
#   of 'be', 'well' adverb) -- reported separately for transparency.
NON_INVENTORY_AMBIGUOUS = {"its", "were", "well"}

GREETING = re.compile(r"^(hi|hello|hey|dear|good\s+(morning|afternoon|evening)|greetings|yo)\b", re.I)
SIGNOFF = re.compile(r"(thanks|thank you|regards|best|cheers|sincerely|warmly|xoxo|kisses?)\s*[.!]?\s*$", re.I)

RESPONSE_WORDS = {"yes", "no", "ok", "okay", "sure", "fine", "nope", "yep",
                  "maybe", "thanks", "done", "correct", "right", "wrong",
                  "agreed", "good", "great", "wow", "huh", "what", "whoops"}

# ------------------------------------------------------ feature extraction
def extract_features(text):
    """v2 per-message feature record. Superset of the original definitions;
    original-named fields keep the original computation exactly."""
    t = text
    sents_a = sentences_a(t)
    sents_b = sentences_b(t)
    sents_c = sentences_c(t)
    toks = tokens(t)
    f = {}
    f["chars"] = len(t)
    f["words"] = len(t.split())
    f["n_tokens"] = len(toks)
    f["n_sents_a"], f["n_sents_b"], f["n_sents_c"] = len(sents_a), len(sents_b), len(sents_c)
    f["single_a"] = 1 if f["n_sents_a"] == 1 else 0
    f["single_b"] = 1 if f["n_sents_b"] == 1 else 0
    f["single_c"] = 1 if f["n_sents_c"] == 1 else 0
    f["sent_lens_a"] = [len(tokens(s)) for s in sents_a]
    f["sent_lower_a"] = sum(1 for s in sents_a if s[:1].islower())
    f["sent_lower_b"] = sum(1 for s in sents_b if s[:1].islower())
    f["msg_initial_lower"] = 1 if t[:1].islower() else 0
    f["no_terminal_punct"] = 0 if re.search(r"[.!?\"')]\s*$", t.strip()) else 1

    # commas
    f["commas"] = t.count(",")
    f["space_before_comma"] = len(re.findall(r"\s,", t))
    f["no_space_after_comma"] = len(re.findall(r",\S", t))
    f["comma_line_start"] = len(re.findall(r"(?:^|\n)[ \t]*,", t))
    f["double_comma_count"] = len(re.findall(r",,+", t))          # runs of >=2 commas (each maximal run counted once)
    f["comma_run_len"] = max((len(m) for m in re.findall(r",+", t)), default=0)
    f["dc_run3plus"] = 1 if re.search(r",{3,}", t) else 0
    ts = t.strip()
    f["dc_at_end"] = 1 if re.search(r",{2,}\s*$", ts) else 0
    f["dc_mid"] = 1 if (re.search(r",{2,}", ts) and not re.search(r",{2,}\s*$", ts)) else 0
    f["comma_space_comma"] = len(re.findall(r",\s+,", t))
    f["double_comma"] = 1 if ",," in t else 0  # original def (presence of ',,')

    # dots
    f["double_period"] = 1 if re.search(r"(?<!\.)\.\.(?!\.)|\.\s+\.", t) else 0  # original def
    f["dot2_exact"] = len(re.findall(r"(?<!\.)\.\.(?!\.)", t))
    f["dot_space_dot"] = len(re.findall(r"\.\s+\.", t))
    f["dot3_exact"] = len(re.findall(r"(?<!\.)\.{3}(?!\.)", t))
    f["dot4plus"] = len(re.findall(r"\.{4,}", t))
    f["dot_run_max"] = max((len(m) for m in re.findall(r"\.+", t)), default=0)
    f["terminal_dotrun"] = 1 if re.search(r"\.{2,}\s*$", ts) else 0
    f["ellipsis"] = 1 if re.search(r"\.{3}", t) else 0          # original def
    f["ellipsis_4plus"] = 1 if re.search(r"\.{4,}", t) else 0   # original def

    # other punctuation / lexicals
    f["exclaims"] = t.count("!")
    f["exclaim_msg"] = 1 if "!" in t else 0
    f["question_marks"] = t.count("?")
    f["questions_a"] = sum(1 for s in sents_a if s.rstrip().endswith("?"))
    f["allcaps_words"] = sum(1 for w in toks if len(w) >= 3 and w.isupper() and w.isalpha())
    i_lower = sum(1 for w in toks if w == "i")
    i_upper = sum(1 for w in toks if w == "I")
    f["i_tokens"] = i_lower + i_upper
    f["i_lowercase"] = i_lower
    f["first_person"] = sum(1 for w in toks if w.lower() in ("i", "me", "my", "mine"))
    f["please"] = sum(1 for w in toks if w.lower() == "please")
    f["thanks_words"] = sum(1 for w in toks if w.lower() in ("thanks", "thank"))

    # structural
    f["question_only"] = 1 if sents_a and all(s.rstrip().endswith("?") for s in sents_a) and len(toks) <= 20 else 0
    f["imperative_a"] = sum(1 for s in sents_a if tokens(s) and tokens(s)[0].lower() in IMPERATIVES)
    f["imperative_a_qfilter"] = sum(1 for s in sents_a if tokens(s) and tokens(s)[0].lower() in IMPERATIVES and not s.rstrip().endswith("?"))
    f["verbless_short"] = 1 if (len(toks) <= 8 and not any(w.lower() in VERBS_ORIG for w in toks)) else 0
    f["verbless_short_ext"] = 1 if (len(toks) <= 8 and not any(w.lower() in VERBS_EXT for w in toks)) else 0
    # fragment typology for messages flagged verbless under the ORIGINAL def
    if f["verbless_short"]:
        if len(toks) <= 1:
            f["verbless_type"] = "single_word"
        elif ts.endswith("?"):
            f["verbless_type"] = "question_fragment"
        elif len(toks) >= 2 and all(w.lower() in RESPONSE_WORDS for w in toks):
            f["verbless_type"] = "standalone_response"
        else:
            f["verbless_type"] = "noun_or_adj_phrase"
    else:
        f["verbless_type"] = ""
    f["greeting_start"] = 1 if GREETING.match(ts) else 0
    last_lines = " ".join(ts.split("\n")[-3:]).strip()
    f["signoff_end"] = 1 if SIGNOFF.search(last_lines) else 0

    # contraction inventory per message (plain and apostrophe'd per key)
    plain = Counter()
    apo = Counter()
    for w in toks:
        wl = w.lower()
        if "'" in wl:
            if wl.replace("'", "") in CONTRACTIONS:
                apo[wl.replace("'", "")] += 1
        elif wl in CONTRACTIONS:
            plain[wl] += 1
    f["contr_plain"] = dict(plain)
    f["contr_apo"] = dict(apo)
    f["contr_plain_total"] = sum(plain.values())
    f["contr_apo_total"] = sum(apo.values())
    # corrected: exclude plain tokens that are legitimate standalone words
    f["contr_plain_unambig"] = sum(v for k, v in plain.items() if k not in AMBIGUOUS_PLAIN)
    # transparently track ambiguous + non-inventory homographs
    f["contr_plain_ambig"] = sum(v for k, v in plain.items() if k in AMBIGUOUS_PLAIN)
    for k in NON_INVENTORY_AMBIGUOUS:
        f[f"homograph_{k}"] = sum(1 for w in toks if w.lower() == k)
    f["homograph_its_apo"] = sum(1 for w in toks if w.lower() == "it's")
    f["homograph_were_apo"] = sum(1 for w in toks if w.lower() == "we're")
    return f

# ----------------------------------------------------------- thread keys
def subject_stem(subject):
    s = subject.strip().lower()
    if s in ("", "(no subject)"):
        return ""
    # strip reply/forward prefixes repeatedly
    rest, again = s, True
    while again:
        again = False
        for p in ("re:", "re", "fwd:", "fwd", "fw:", "fw", "fwd"):
            if rest.startswith(p):
                rest = rest[len(p):].strip()
                again = True
    if rest.strip(" .:"):
        rest = rest.strip(" .:")
    else:
        rest = ""
    return re.sub(r"[^a-z0-9]", "", rest)

def name_stem(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

class UnionFind:
    def __init__(self, n):
        self.p = list(range(n))
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra

# ------------------------------------------------------------ statistics
def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (p, max(0.0, centre - half), min(1.0, centre + half))

def fisher_2x2(k1, n1, k2, n2):
    table = [[k1, n1 - k1], [k2, n2 - k2]]
    oddsr, p = sps.fisher_exact(table, alternative="two-sided")
    return p, oddsr

def rate_ratio_ci(k1, n1, k2, n2, z=1.96):
    """Katz log-method CI for the rate ratio; Haldane-Anscombe 0.5 correction
    when a zero cell appears."""
    a, c = k1, k2
    if a == 0 or c == 0:
        a, c = a + 0.5, c + 0.5
        n1, n2 = n1 + 0.5, n2 + 0.5
    rr = (a / n1) / (c / n2)
    se = math.sqrt(1.0 / a - 1.0 / n1 + 1.0 / c - 1.0 / n2)
    lo = rr * math.exp(-z * se)
    hi = rr * math.exp(z * se)
    return rr, lo, hi

def cohens_h(p1, p2):
    return 2 * math.asin(math.sqrt(min(max(p1, 0), 1))) - 2 * math.asin(math.sqrt(min(max(p2, 0), 1)))

def prop_compare(k1, n1, k2, n2):
    """Message-level binary feature comparison: full stat block."""
    p_fish, oddsr = fisher_2x2(k1, n1, k2, n2)
    r1 = k1 / n1 if n1 else 0.0
    r2 = k2 / n2 if n2 else 0.0
    rr, rr_lo, rr_hi = rate_ratio_ci(k1, n1, k2, n2)
    h = cohens_h(r1, r2)
    _, w1lo, w1hi = wilson(k1, n1)
    _, w2lo, w2hi = wilson(k2, n2)
    return {"ep": {"k": k1, "n": n1, "rate": r1, "wilson": [w1lo, w1hi]},
            "oc": {"k": k2, "n": n2, "rate": r2, "wilson": [w2lo, w2hi]},
            "rate_ratio": rr, "rr_ci": [rr_lo, rr_hi], "odds_ratio": oddsr,
            "p_fisher": p_fish, "cohens_h": h}

def mannwhitney(x1, x2):
    """Mann-Whitney U two-sided + rank-biserial effect size."""
    if len(x1) == 0 or len(x2) == 0:
        return None
    U, p = sps.mannwhitneyu(x1, x2, alternative="two-sided")
    rbc = 2 * U / (len(x1) * len(x2)) - 1  # rank-biserial (EP-minus-OC direction)
    return {"U": float(U), "p": float(p), "rank_biserial": float(rbc),
            "median_ep": float(sorted(x1)[len(x1)//2]) if x1 else None,
            "median_oc": float(sorted(x2)[len(x2)//2]) if x2 else None}

def bh_fdr(pvals):
    """Benjamini-Hochberg FDR: returns q-values in the input order."""
    m = len(pvals)
    idx = sorted(range(m), key=lambda i: (pvals[i], i))
    q = [0.0] * m
    prev = 1.0
    for rank_i in range(m, 0, -1):
        i = idx[rank_i - 1]
        val = min(prev, pvals[i] * m / rank_i)
        q[i] = val
        prev = val
    return q

def cluster_bootstrap_rate(keys, values, n_boot=2000, seed=17):
    """Thread-aware bootstrap CI for the MEAN of a per-message value,
    resampling whole threads (clusters) with replacement."""
    import numpy as np
    rng = np.random.default_rng(seed)
    g = defaultdict(list)
    for k, v in zip(keys, values):
        g[k].append(v)
    groups = list(g.values())
    gidx = np.arange(len(groups))
    gsum = np.array([sum(x) for x in groups], dtype=float)
    gcnt = np.array([len(x) for x in groups], dtype=float)
    stats_arr = np.empty(n_boot)
    for b in range(n_boot):
        sel = rng.integers(0, len(groups), size=len(groups))
        stats_arr[b] = gsum[sel].sum() / max(gcnt[sel].sum(), 1e-9)
    lo, hi = np.percentile(stats_arr, [2.5, 97.5])
    point = sum(gsum) / sum(gcnt)
    return {"mean": float(point), "ci95": [float(lo), float(hi)],
            "n_groups": len(groups)}

def cluster_bootstrap_diff(keys, v1, v2, n_boot=2000, seed=17):
    """Thread-aware bootstrap CI for the DIFFERENCE of two rates over the same
    group structure (v1, v2 aligned per message)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    g = defaultdict(lambda: [[], []])
    for k, a, b in zip(keys, v1, v2):
        g[k][0].append(a)
        g[k][1].append(b)
    groups = list(g.values())
    n = len(groups)
    stats_arr = np.empty(n_boot)
    for i in range(n_boot):
        sel = rng.integers(0, n, size=n)
        m1 = sum(sum(groups[j][0]) for j in sel)
        c1 = sum(len(groups[j][0]) for j in sel)
        m2 = sum(sum(groups[j][1]) for j in sel)
        c2 = sum(len(groups[j][1]) for j in sel)
        stats_arr[i] = (m1 / max(c1, 1e-9)) - (m2 / max(c2, 1e-9))
    lo, hi = np.percentile(stats_arr, [2.5, 97.5])
    m1 = sum(x for g_ in groups for x in g_[0]) / max(sum(len(g_[0]) for g_ in groups), 1)
    m2 = sum(x for g_ in groups for x in g_[1]) / max(sum(len(g_[1]) for g_ in groups), 1)
    return {"diff": float(m1 - m2), "ci95": [float(lo), float(hi)], "n_groups": n}

def jitter_proportion_ci(k, n):
    """Wilson CI wrapper returning plain floats."""
    _, lo, hi = wilson(k, n)
    return [lo, hi]
