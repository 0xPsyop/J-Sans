#!/usr/bin/env python3
"""
sv2_manual_verdicts.py -- Analyst verdicts from manual context inspection
(local inspection only; no corpus text is reproduced in deliverables).

Source dumps: work/sv2_inspect_contractions.txt (EP) and the OC inline dump
produced during the run of this stage. Every ambiguous plain-form occurrence
("ill", "id", "cant", "wont" -- plain forms that are also legitimate English
words) was individually reviewed in context and classified as:
   genuine contraction  (e.g. "ill pay" = I'll)
   standalone word      (e.g. "name ID", "ill advised", "wont to do" = wont/adj)
"""

# ---- EP corpus (12 ambiguous plain occurrences in total) ----
EP_VERDICTS = {
    # cant: 3 occurrences, all genuine apostrophe-less "can't"
    "cant": {"total": 3, "genuine": 3, "standalone": 0,
             "rationale": "all 3 occurrences read as 'can't' in context"},
    # id: 5 occurrences, ALL the noun 'ID' (identity) -- none are "I'd"
    "id": {"total": 5, "genuine": 0, "standalone": 5,
           "rationale": "all occurrences are the noun 'ID' ('name ID', 'a good id')"},
    # ill: 4 occurrences -- 1 genuine "I'll" ('ill pay'), 3 adjective 'ill'
    "ill": {"total": 4, "genuine": 1, "standalone": 3,
            "rationale": "'ill pay' = I'll; 'made me ill', 'ill advised', 'very ill' = adjective"},
    # wont: 0 occurrences
    "wont": {"total": 0, "genuine": 0, "standalone": 0, "rationale": "not present"},
}

# ---- OC comparison corpus (41 ambiguous plain occurrences in total) ----
OC_VERDICTS = {
    # cant: none
    "cant": {"total": 0, "genuine": 0, "standalone": 0},
    # ill: 17 -- 6 genuine "I'll", 11 adjective 'ill' (incl. quoted prose)
    "ill": {"total": 17, "genuine": 6, "standalone": 11,
            "rationale": "6 read as I'll ('ill call you', 'ill be back', 'ill get specs', "
                         "'ill set ... up', 'ill give u call', 'ill tell you'); "
                         "11 adjective ('ill informed', 'ill grace', 'ill repute', "
                         "'ill individuals', 'too ill', 'becomes ill', 'is ill')"},
    # id: 20 -- 1 genuine "I'd" ('crew id do it for less'); 19 noun/header
    # ('Message ID' / 'Exim id' quoted-header remnants, 'tax ID', 'photo ID', ...)
    "id": {"total": 20, "genuine": 1, "standalone": 19,
           "rationale": "19 are the noun 'ID' or quoted email-header remnants "
                        "('Message ID', 'Exim id', 'session id'); 1 genuine I'd"},
    # wont: 4 -- 3 genuine "won't"; 1 archaic adjective 'wont' ("wont to do")
    "wont": {"total": 4, "genuine": 3, "standalone": 1,
             "rationale": "3 read as won't; 1 'wont to do' = adjective 'wont'"},
}

EP_PER_MSG = {
    # msg_index (position in the EP message list): (genuine, standalone)
    45: (1, 0),    # cant -> genuine "can't"
    138: (2, 0),   # cant x2 -> genuine "can't"
    632: (1, 0),   # ill -> genuine "I'll"
    70: (0, 4),    # id x4 -> noun 'ID'
    806: (0, 1),   # id -> noun
    882: (0, 1),   # ill -> adjective
    1052: (0, 1),  # ill -> adjective ('ill advised')
    1771: (0, 1),  # ill -> adjective
}

def corrected_counts():
    """(ep_plain_genuine, oc_plain_genuine, ep_false, oc_false)"""
    ep_false = sum(v["standalone"] for v in EP_VERDICTS.values())
    oc_false = sum(v["standalone"] for v in OC_VERDICTS.values())
    return ep_false, oc_false
