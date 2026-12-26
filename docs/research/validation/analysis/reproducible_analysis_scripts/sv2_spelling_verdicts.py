#!/usr/bin/env python3
"""
sv2_spelling_verdicts.py -- Analyst verdicts for the spelling-deviation
inventory (Phase 4). Every candidate's corpus contexts were inspected
locally (work/sv2_inspect_spelling.txt); each token is assigned one of:

  1 verified_recurring_deviation  >=2 DISTINCT underlying texts (after
      near-duplicate collapse) AND contextually a genuine misspelling/typo
  2 possible_but_insufficient      same-message near-duplicates inflate the
      message count to >=2 but only ONE distinct text supports it
  3 legitimate_or_context_dependent   legitimate word, clipping, contraction
      or context-appropriate alternative spelling
  4 false_positive                 legitimate English word or proper noun
  5 uncertain                       intended word or status unclear

Near-duplicate collapse: messages sharing the first 60 normalised characters
(only 59/2222 EP messages = 2.7% live in such groups, but they matter at the
margin where a 2-message 'recurrence' is the whole claim).
"""

# intended words for every genuine deviation candidate (reported 20 + new)
INTENDED = {
    # --- original 20 (re-verified) ---
    "wiht": "with", "caribean": "caribbean", "tomorw": "tomorrow",
    "immediatly": "immediately", "obvioulsy": "obviously", "excercise": "exercise",
    "availble": "available", "absolutly": "absolutely", "commision": "commission",
    "threee": "three", "addtion": "addition", "statments": "statements",
    "attorny": "attorney", "waht": "what", "litle": "little",
    "locak": "local", "tomor": "tomorrow", "prostituion": "prostitution",
    "persoal": "personal",
    # --- new candidates found by independent discovery / csv auto list ---
    "acording": "according", "appraochd": "approached", "aprt": "part",
    "backround": "background", "bankrupty": "bankruptcy", "bettter": "better",
    "bough": "bought", "businesss": "business", "caribeean": "caribbean",
    "colums": "columns", "comission": "commission", "consistant": "consistent",
    "comparision": "comparison", "contruction": "construction",
    "credibilty": "credibility", "damamge": "damage", "enought": "enough",
    "excercises": "exercises", "finsh": "finish", "freindship": "friendship",
    "frineds": "friends", "garding": "regarding (split 're garding')",
    "grad": "grand ('grad jury')", "gret": "great", "howeverm": "however",
    "innacurate": "inaccurate", "interst": "interest", "investigatin": "investigating",
    "itpossible": "it possible (space deletion)", "knowldge": "knowledge",
    "mininster": "minister", "pleae": "please", "posesions": "possessions",
    "posession": "possession", "previoulsy": "previously", "previouly": "previously",
    "proceding": "proceedings", "readilly": "readily", "repsonse": "response",
    "requirment": "requirement", "ridicoulous": "ridiculous", "scheudle": "schedule",
    "shoudl": "should", "shoulod": "should", "shouold": "should",
    "simialr": "similar", "sned": "sent", "statment": "statement",
    "thnaks": "thanks", "thnks": "thanks", "vist": "visit",
    "wnat": "want", "woud": "would", "weill": "will",
    # additional candidates verified during the default-bucket audit
    "bellieve": "believe", "confrim": "confirm", "comparision": "comparison",
    "consistant": "consistent",
}

# category-2: genuine misspelling candidates whose recurrence collapses to a
# SINGLE distinct underlying text after near-duplicate removal (dup inflates
# the raw count to >=2) -- plus proper-name variants (weaker evidence)
CAT2 = {
    "abilty": "3 occurrences in one text duplicated twice", "accountung": "",
    "addresss": "", "andd": "", "assited": "", "boyfrend": "",
    "bough": "real word used for 'bought'; one distinct text", "btween": "",
    "captial": "", "cirumstances": "", "confiremed": "", "detecive": "",
    "electrrical": "3 occurrences all in one duplicated text", "gilrs": "",
    "girlfiedn": "", "initally": "6 occurrences, one distinct text",
    "invioces": "", "justifiy": "", "legislatvie": "", "motivatin": "",
    "multiplie": "", "obviousy": "same family as obvioulsy; one distinct text",
    "poistion": "", "reallize": "", "receieved": "", "recieving": "",
    "responsiblity": "", "retunred": "", "solication": "variant in the "
    "solicitation family; one distinct text", "solitciation": "variant in the "
    "solicitation family; one distinct text", "stateements": "variant of the "
    "statement family; one distinct text", "stresss": "", "succesful": "",
    "suppossed": "", "ususally": "", "woth": "3 occurrences, all one text",
    "prostittion": "variant in the prostitution family; one distinct text",
    "bankrupty": "",
    "andrews": "proper-name variant ('Prince Andrews' for Prince Andrew); "
              "recurring across 2 texts but proper names are weak evidence",
    "ammerlin": "proper-name variant of the pilot's name; 2 texts, weak evidence",
}

# category-3 notes (legitimate / context-dependent)
CAT3 = {
    "geneve": "French spelling of Geneva (breakfast context with a French speaker); "
              "context-appropriate alternative, not a pure misspelling",
    "calif": "telegraphic clipping of California (used in itinerary shorthand)",
    "morn": "telegraphic clipping of morning (itinerary shorthand)",
    "goin": "informal clipping of going (email register, not a typo)",
    "tomor": "deliberate shortening of tomorrow rather than a typo (classification 1 "
             "by recurrence; treated as clipping-type deviation)",
    "cant": "contraction of can't (orthographic, handled in the contraction analysis)",
    "abigails": "possessive 'Abigail's' with dropped apostrophe; the name itself is "
                "spelled correctly",
    "youve": "contraction you've without apostrophe",
    "effecting": "'effecting' is a correctly spelled word (affect/effect usage "
                 "confusion, not a spelling deviation)",
    "defiantly": "'defiantly refused' is contextually correct usage of a real word",
    "bofc": "quoted email-header address remnant, not authored prose",
    "couldn": "apostrophe mangling in quoted text ('couldn't' exported as "
              "'couldn t'); artifact of the export, not authored spelling",
}

# category-5 (uncertain)
CAT5 = {
    "docl": "intended word unclear (proposal/renovation context); single distinct "
            "text only; cannot be classified",
    "pulty": "possible proper name ('pulty the developer'); unclear",
    "lipd": "occurs inside a garbled name/medication list; unclear",
    "gtro": "occurs inside a garbled list; unclear",
    "phain": "likely a person's name ('tell john phain'); name spelling, not a "
             "common-word deviation",
}

# category-4 (false positives: legitimate words or proper nouns)
CAT4_WORDS = set("""
addiction admits alleges ally arabia armed ashamed assad avail available bach
baggins barnaby betsy bilbo blink blurb boast bounce bragging burger bury
cartoon cautious centric centrist certainty cherish clocks closest coercing
colbert comely complained concede conflicted convincing corrects covert crowded
custody dawn dennet denial destroys dies disguised divisive doomed elections
eventual examine excitedly fake falsely familial families fears felon fewick
financier finesse funky gellman generously guermante hackel halls hamad hans
headline hint hostess ignores improperly indicted informative inherent
inventions israelis janusch jenny jpost juries kicking kissing leahy leaked
leap lefky legs liar liberal likened limiting lion mapp margie marginal martins
meanings molyneaux mouse mystery nells nytimes obliged offenders omission
parlor participant pesner phrase pimped plotz plush practices preparers prides
probation professionally prosecuted prosecuting proved publisher pulls punish
quietly rapid readily rebut recareys reform rehab relies rely reminds roots rope
saga saige scathing screwing sequel settles severe severely shocks shove sifting
significance sinks situate slavery slaves sleaze solemn stake startups strap
strippers summed sums takers tampa taught termed thinly threaten ties touts
tumor turning visitor voices voters watched weaker wedge yoga
supreme indict termed stake suggestive prosecutorial rehab rebut discontent
ties doomed liar oddly rendition roofs consisted collective prosecuted climbed
alleges celebrity graydon severely youngest weill admitting innocence bragging
disagree guilt dismay jelnik pedantic pimping hesitant adamant muppet windbag
overpaid unaware surveilled unheard allessi takers deutsch dies muppet mongolia
nuclear influx
""".split())
CAT4 = CAT4_WORDS

# error families: the intended word recurs with VARIANT misspellings
FAMILIES = {
    "caribbean": ["caribean", "caribeean"],
    "tomorrow": ["tomorw", "tomor"],
    "should": ["shouold", "shoulod", "shoudl"],
    "statement(s)": ["statments", "statment", "stateements"],
    "previously": ["previouly", "previoulsy"],
    "exercise": ["excercise", "excercises"],
    "commission": ["commision", "comission"],
    "solicitation/prostitution": ["prostituion", "prostittion", "solication", "solitciation"],
    "possession(s)": ["posession", "posesions"],
    "friend(ship)": ["freindship", "frineds"],
    "grand jury": ["grad", "jurys"],
    "receiving": ["receieved", "recieving"],
}
