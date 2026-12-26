#!/usr/bin/env python3
"""Corpus-derived, rule-driven synthetic text transformation engine.

This engine produces ACTUAL modified text (unlike the OpenType font, which only
changes glyph rendering). It loads the same ``rules/*.json`` database that drives
the OpenType feature generator, the research-to-implementation mapping and tests.

Design principles:
  * Deterministic by default via a reproducible integer seed (Mulberry32).
  * Meaning-preserving: protected spans (URLs, emails, code, numbers, dates,
    money, proper nouns, acronyms, file paths) are never modified.
  * Transparent: every edit is logged with its rule ID, category and validated
    corpus evidence; the original text is always retained separately.
  * Era-matched: Yahoo 2002-2008 and BlackBerry 2013-2019 rules never mix in
    the default profiles; the experimental combined profile is explicitly playful.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RULES_DIR = ROOT / "rules"

INTENSITY_LEVEL = {"light": 1, "medium": 2, "heavy": 3}

# Filler phrases with no factual content, ordered longest first.
FILLERS_LIGHT = [
    r"^I hope this (?:email|message) finds you well[,.\s]*",
    r"^Just following up on (?:this|our|the)\b[,]?\s*",
    r"^I just wanted to (?:let you know|check in|follow up|say)\s+that\s+",
    r"^I am writing to (?:let you know|inform you|follow up on)\s+",
    r"^Please be advised that\s+",
    r"^Thank you for your (?:email|message|reply|note)[,.\s]*",
    r"^I appreciate your (?:email|message|note)[,.\s]*",
    r"^As discussed[,]?\s*",
]
FILLERS_MEDIUM = [
    r"\bfor the purpose of\b", r"\bdue to the fact that\b", r"\bin the event that\b",
    r"\bat this point in time\b", r"\bwith regard to\b", r"\bin spite of the fact that\b",
    r"\bhas the ability to\b", r"\bis able to\b", r"\bin order to\b",
    r"\bmake a decision\b", r"\bprior to\b", r"\bsubsequent to\b",
    r"\ba number of\b", r"\bhowever,?\s+in fact\b", r"\bI think that\b",
    r"\bI believe that\b", r"\bI would say that\b", r"\bjust to let you know\b",
    r"\bas a matter of fact\b",
]
FILLERS_HEAVY = [
    r"\bIt is important to note that\b", r"\bIt should be noted that\b",
    r"\bPlease note that\b", r"\bFor your information\b", r"\bAs I mentioned earlier\b",
    r"\bfrom my perspective\b", r"\bin my opinion\b", r"\bkindly\b",
]
FILLER_REPLACEMENTS = {
    "for the purpose of": "for",
    "due to the fact that": "because",
    "in the event that": "if",
    "at this point in time": "now",
    "with regard to": "about",
    "in spite of the fact that": "despite",
    "has the ability to": "can",
    "is able to": "can",
    "in order to": "to",
    "make a decision": "decide",
    "prior to": "before",
    "subsequent to": "after",
    "a number of": "several",
    "however, in fact": "but",
    "i think that": "",
    "i believe that": "",
    "i would say that": "",
    "just to let you know": "",
    "as a matter of fact": "",
}

PROTECTED_PROPER_NOUNS = {
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
    "google", "yahoo", "blackberry", "microsoft", "apple", "amazon", "facebook",
    "iphone", "ipad", "android", "windows", "linux", "america", "american",
    "europe", "european", "london", "paris", "berlin", "new", "york", "washington",
    "california", "florida", "caribbean", "senate", "congress", "supreme", "court",
    "god", "jesus", "chrome", "safari", "firefox", "python", "javascript", "openType",
}

TITLE_PREFIXES = {"mr", "mrs", "ms", "dr", "prof", "sir", "lord", "president", "senator"}

PROFILE_RATES = {
    "core": {
        "msg_lower": 0.738,
        "sent_lower": 0.513,
        "contraction": 0.117,
        "double_comma": 0.0,
        "space_before_comma": 0.0,
        "double_period": 0.0,
        "question_only": 0.061,
    },
    "yahoo": {
        "msg_lower": 0.800,
        "sent_lower": 0.590,
        "contraction": 0.067,
        "double_comma": 0.270,
        "space_before_comma": 0.210,
        "double_period": 0.231,
        "question_only": 0.037,
    },
    "blackberry": {
        "msg_lower": 0.500,
        "sent_lower": 0.410,
        "contraction": 0.326,
        "double_comma": 0.022,
        "space_before_comma": 0.118,
        "double_period": 0.083,
        "question_only": 0.155,
    },
    "experimental": {
        "msg_lower": 0.740,
        "sent_lower": 0.513,
        "contraction": 0.326,
        "double_comma": 0.270,
        "space_before_comma": 0.210,
        "double_period": 0.231,
        "question_only": 0.155,
    },
}

PROFILE_RULE_SETS = {
    "core": {
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "ss04_verified_spelling_deviations", "struct_short_message_compression",
        "struct_single_sentence", "struct_greeting_suppression",
        "restraint_exclamation_reduction", "restraint_allcaps_reduction",
    },
    "yahoo": {
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "ss04_verified_spelling_deviations", "struct_short_message_compression",
        "struct_single_sentence", "struct_greeting_suppression",
        "restraint_exclamation_reduction", "restraint_allcaps_reduction",
        "yahoo_double_comma", "yahoo_space_before_comma",
    },
    "blackberry": {
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "ss04_verified_spelling_deviations", "struct_short_message_compression",
        "struct_single_sentence", "struct_greeting_suppression",
        "restraint_exclamation_reduction", "restraint_allcaps_reduction",
        "bb_apostropheless_contractions", "bb_question_only_selection",
    },
    "experimental": {
        "core_lowercase_message_openings", "core_lowercase_sentence_openings",
        "ss04_verified_spelling_deviations", "struct_short_message_compression",
        "struct_single_sentence", "struct_greeting_suppression",
        "restraint_exclamation_reduction", "restraint_allcaps_reduction",
        "yahoo_double_comma", "yahoo_space_before_comma",
        "bb_apostropheless_contractions", "experimental_double_period",
        "struct_verbless_fragments", "experimental_imperative_openings",
        "restraint_please_reduction", "bb_question_only_selection",
    },
}


def load_rules():
    return {
        "style": json.loads((RULES_DIR / "style_rules.json").read_text(encoding="utf-8")),
        "spelling": json.loads((RULES_DIR / "spelling_deviations.json").read_text(encoding="utf-8")),
        "exclusions": json.loads((RULES_DIR / "exclusions.json").read_text(encoding="utf-8")),
    }


class Mulberry32:
    """Small, deterministic, reproducible PRNG shared with the browser engine."""
    def __init__(self, seed: int):
        self.state = seed & 0xFFFFFFFF

    def random(self) -> float:
        self.state = (self.state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0


@dataclass
class Change:
    rule_id: str
    category: str
    feature: str
    before: str
    after: str
    evidence: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


ATOM_PATTERN = re.compile(
    r"(?P<fence>```[\s\S]*?```)"
    r"|(?P<inline>`[^`\n]+`)"
    r"|(?P<url>\bhttps?://[^\s<>]+|\bwww\.[^\s<>]+)"
    r"|(?P<email>\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b)"
    r"|(?P<path>(?:\b[A-Za-z]:\\|(?<=[\s(])/)[A-Za-z0-9_./\\:\-]+)"
    r"|(?P<datetime>\b\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b|\b\d{1,2}:\d{2}\b|\b(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2}(?:,?\s+\d{4})?\b|\b\d{1,2}\s*(?:am|pm)\b)"
    r"|(?P<money>[$€£¥₹]\s?\d[\d,.]*[kKmMbB]?|\b\d[\d,.]*\s?(?:USD|EUR|GBP|dollars?|euros?|pounds?)\b|\b\d+[kKmMbB]\b)"
    r"|(?P<number>\b\d[\d,.:]*\b)"
    r"|(?P<word>[A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’][A-Za-zÀ-ÖØ-öø-ÿ]+)?)"
    r"|(?P<space>\s+)"
    r"|(?P<punct>[^\sA-Za-zÀ-ÖØ-öø-ÿ])",
    re.UNICODE,
)


def tokenize(text: str) -> list[dict]:
    """Return contiguous atoms with a protection class."""
    atoms = []
    plain_word_seq = []
    for m in ATOM_PATTERN.finditer(text):
        kind = m.lastgroup
        val = m.group()
        if kind == "word":
            is_acronym = len(val) >= 2 and val.isupper() and val.isalpha()
            is_protected = val.lower() in PROTECTED_PROPER_NOUNS
            prev = plain_word_seq[-1] if plain_word_seq else ""
            prev_title = prev.lower().rstrip(".") in TITLE_PREFIXES
            # Mid-message capitalised words are treated as proper names to preserve them.
            mid_capital = len(val) > 1 and val[0].isupper() and bool(prev) and not prev.endswith((".", "!", "?", "\n"))
            if is_acronym or is_protected or prev_title or mid_capital:
                kind = "proper"
            plain_word_seq.append(val)
        atoms.append({"text": val, "kind": kind})
    return atoms


class Transformer:
    def __init__(self, rules=None, profile: str = "core", intensity: str = "medium",
                 seed: int = 2008, features: dict[str, bool] | None = None):
        self.db = rules or load_rules()
        self.rule_map = {r["id"]: r for r in self.db["style"]["rules"]}
        self.spelling = self.db["spelling"]["canonical_to_deviations"]
        self.contractions = self.db["style"]["contraction_forms"]
        self.profile = profile if profile in PROFILE_RULE_SETS else "core"
        self.intensity = intensity if intensity in INTENSITY_LEVEL else "medium"
        self.level = INTENSITY_LEVEL[self.intensity]
        self.rng = Mulberry32(seed)
        self.seed = seed
        self.enabled = {k: True for k in PROFILE_RULE_SETS[self.profile]}
        if features:
            for k, v in features.items():
                if k in self.rule_map or k in PROFILE_RULE_SETS["experimental"]:
                    self.enabled[k] = bool(v)
        self.rates = PROFILE_RATES[self.profile]
        self.changes: list[Change] = []

    def on(self, rule_id: str) -> bool:
        return bool(self.enabled.get(rule_id, False))

    def rule_evidence(self, rule_id: str) -> dict:
        r = self.rule_map.get(rule_id, {})
        ev = r.get("evidence", {})
        return {k: ev.get(k) for k in ("epstein_rate", "comparison_rate", "rate_ratio", "univariate_auc", "era_yahoo", "era_blackberry") if ev.get(k) is not None}

    def log(self, rule_id: str, before: str, after: str, category: str | None = None):
        r = self.rule_map.get(rule_id, {})
        self.changes.append(Change(
            rule_id=rule_id,
            category=category or r.get("group", "orthographic"),
            feature=r.get("feature", rule_id),
            before=before,
            after=after,
            evidence=self.rule_evidence(rule_id),
        ))

    def transform(self, text: str) -> dict:
        self.rng = Mulberry32(self.seed)
        self.changes = []
        original = text
        atoms = tokenize(text)
        segs = [{"text": a["text"], "kind": a["kind"], "rule": None} for a in atoms]

        def full():
            return "".join(s["text"] for s in segs)

        def replace_span(i: int, j: int, new_text: str, rule_id: str, category: str | None = None):
            """Replace segments [i, j) with a single segment recording the rule."""
            before = "".join(s["text"] for s in segs[i:j])
            if before == new_text:
                return False
            segs[i:j] = [{"text": new_text, "kind": "changed", "rule": rule_id}]
            self.log(rule_id, before, new_text, category)
            return True

        def word_at(i: int) -> str | None:
            if 0 <= i < len(segs) and segs[i]["kind"] in ("word",):
                return segs[i]["text"]
            return None

        def eligible_opening(i: int, prev_word: str = "") -> bool:
            w = word_at(i)
            if not w or len(w) < 2 or not w[0].isupper() or not w[1:].islower():
                return False
            if w.lower() in PROTECTED_PROPER_NOUNS or w.lower().rstrip(".") in TITLE_PREFIXES:
                return False
            if prev_word.lower().rstrip(".") in TITLE_PREFIXES:
                return False
            return True

        # 1. Greeting suppression (tier 1, structural)
        if self.on("struct_greeting_suppression"):
            m = re.match(r"^(Hi|Hello|Hey|Dear|Good morning|Good afternoon)\b[,!:]?\s*", full(), re.I)
            if m:
                rest = full()[m.end():]
                name_m = re.match(r"^([A-Z][a-z]+)\s*[,:]?\s*", rest)
                there_m = re.match(r"^there\b[,!:]?\s+", rest, re.I)
                if m.group(1).lower() == "dear" and name_m:
                    # Keep the recipient reference; only drop "Dear ".
                    new_text = name_m.group(0) + rest[name_m.end():]
                elif there_m:
                    # "Hi there," is a generic greeting, not a proper name.
                    new_text = rest[there_m.end():]
                else:
                    new_text = rest
                replace_span(0, len(segs), new_text, "struct_greeting_suppression")
                atoms = tokenize(full())
                segs = [{"text": a["text"], "kind": a["kind"], "rule": None} for a in atoms]
                # A retained recipient name after "Dear <Name>," is a proper noun.
                if m.group(1).lower() == "dear" and name_m:
                    for seg in segs:
                        if seg["kind"] == "word":
                            seg["kind"] = "proper"
                            break

        # 2. Lowercase message opening (tier 1, orthographic)
        if self.on("core_lowercase_message_openings"):
            for i, s in enumerate(segs):
                if s["kind"] == "space":
                    continue
                if eligible_opening(i) and self.rng.random() < self.rates["msg_lower"]:
                    w = word_at(i)
                    replace_span(i, i + 1, w[0].lower() + w[1:], "core_lowercase_message_openings")
                break

        # 3. Lowercase sentence openings (tier 1, orthographic)
        if self.on("core_lowercase_sentence_openings"):
            for i in range(1, len(segs)):
                prev = "".join(s["text"] for s in segs[max(0, i - 3):i])
                if not re.search(r"[.!?]\s+$", prev):
                    continue
                if eligible_opening(i) and self.rng.random() < self.rates["sent_lower"]:
                    w = word_at(i)
                    replace_span(i, i + 1, w[0].lower() + w[1:], "core_lowercase_sentence_openings")

        # 4. Apostrophe-less contractions (tier 2, era-matched)
        if self.on("bb_apostropheless_contractions"):
            supported = {c["canonical"].lower(): c["plain"] for c in self.contractions if c["supported_for_substitution"]}
            rate = self.rates["contraction"] * (0.75 + 0.12 * self.level)
            for i, s in enumerate(segs):
                if s["kind"] != "word" or "'" not in s["text"] and "’" not in s["text"]:
                    continue
                norm = s["text"].replace("’", "'").lower()
                if norm not in supported:
                    continue
                if self.rng.random() > min(rate, 0.5):
                    continue
                plain = supported[norm]
                if s["text"][0].isupper():
                    plain = plain[0].upper() + plain[1:]
                replace_span(i, i + 1, plain, "bb_apostropheless_contractions")

        # 5. Verified spelling deviations (supplementary, category 1 only)
        if self.on("ss04_verified_spelling_deviations"):
            spell_rate = {1: 0.08, 2: 0.18, 3: 0.32}[self.level]
            keys = sorted(self.spelling.keys(), key=lambda k: -len(k))
            for i, s in enumerate(segs):
                if s["kind"] != "word":
                    continue
                low = s["text"].lower()
                for canon in keys:
                    if " " in canon or low != canon.lower():
                        continue
                    entries = self.spelling[canon]
                    total = sum(e["distinct_texts"] for e in entries) or 1
                    if self.rng.random() >= spell_rate:
                        break
                    pick = self.rng.random() * total
                    acc = 0
                    chosen = entries[0]["token"]
                    for e in entries:
                        acc += e["distinct_texts"]
                        if pick <= acc:
                            chosen = e["token"]
                            break
                    out = chosen[0].upper() + chosen[1:] if s["text"][0].isupper() else chosen
                    replace_span(i, i + 1, out, "ss04_verified_spelling_deviations")
                    break

        # 6. Yahoo double comma (tier 2, Yahoo-only contextual approximation)
        if self.on("yahoo_double_comma"):
            eligible = []
            for i in range(1, len(segs) - 1):
                if segs[i]["text"] == "," and segs[i]["kind"] == "punct":
                    prev = segs[i - 1]["text"]
                    nxt = "".join(s["text"] for s in segs[i + 1:i + 3])
                    prev_ch = prev[-1:] if prev else ""
                    if prev_ch.isalpha() and (nxt.startswith(" ") or nxt[:1].isalpha()):
                        eligible.append(i)
            p_msg = min(0.95, self.rates["double_comma"] * (0.6 + 0.25 * self.level))
            if eligible and self.rng.random() < p_msg:
                # 67% word,,word replacement position; mostly a single comma per message.
                picks = sorted(eligible, key=lambda idx: self.rng.random())[:1 if self.level < 3 else 2]
                for idx in picks:
                    # Guard against already doubled commas.
                    around = "".join(s["text"] for s in segs[max(0, idx - 1):idx + 2])
                    if ",," in around:
                        continue
                    replace_span(idx, idx + 1, ",,", "yahoo_double_comma")

        # 7. Yahoo space before comma (tier 2)
        if self.on("yahoo_space_before_comma"):
            p_msg = min(0.95, self.rates["space_before_comma"] * (0.6 + 0.25 * self.level))
            if self.rng.random() < p_msg:
                for i in range(1, len(segs)):
                    if segs[i]["text"] == "," and segs[i]["kind"] == "punct":
                        prev = segs[i - 1]["text"]
                        around = "".join(s["text"] for s in segs[max(0, i - 1):i + 2])
                        if prev and prev[-1].isalpha() and ",," not in around and not prev.endswith(" "):
                            replace_span(i, i + 1, " ,", "yahoo_space_before_comma")
                            break

        # 8. Experimental double periods (tier 3, opt-in, longer messages only)
        if self.on("experimental_double_period") and len(full()) > 50:
            p_msg = self.rates["double_period"] * (0.6 + 0.2 * self.level)
            if self.rng.random() < p_msg:
                for i in range(1, len(segs) - 2):
                    if segs[i]["text"] == "." and segs[i]["kind"] == "punct":
                        prev = segs[i - 1]["text"]
                        after = "".join(s["text"] for s in segs[i + 1:i + 3])
                        if prev and prev[-1].isalpha() and after.startswith(" ") and re.match(r"\s+[a-z]", after):
                            replace_span(i, i + 1, "..", "experimental_double_period")
                            break

        # 9. Restrained exclamation (tier 2)
        if self.on("restraint_exclamation_reduction"):
            for i, s in enumerate(segs):
                if s["text"] == "!" and s["kind"] == "punct" and self.rng.random() < 0.82:
                    replace_span(i, i + 1, ".", "restraint_exclamation_reduction")

        # 10. ALL-CAPS reduction (tier 2)
        if self.on("restraint_allcaps_reduction"):
            for i, s in enumerate(segs):
                w = s["text"]
                if s["kind"] != "word" or len(w) < 3 or not w.isalpha() or not w.isupper():
                    continue
                if w.lower() in PROTECTED_PROPER_NOUNS or len(w) <= 4 or self.rng.random() > 0.88:
                    continue
                replace_span(i, i + 1, w.capitalize(), "restraint_allcaps_reduction")

        # 11. Generic politeness markers (tier 2, opt-in)
        if self.on("restraint_please_reduction"):
            for i, s in enumerate(segs):
                if s["kind"] == "word" and s["text"].lower() == "please" and self.rng.random() < 0.7:
                    # Do not remove "please" after a comma in a conditional/negated clause.
                    prev = "".join(x["text"] for x in segs[max(0, i - 3):i]).lower()
                    if "not " in prev or "if " in prev:
                        continue
                    nxt = "".join(x["text"] for x in segs[i + 1:i + 3]) if i + 1 < len(segs) else ""
                    repl = "" if nxt.startswith(" ") else " "
                    replace_span(i, i + 1, repl, "restraint_please_reduction")
                    break

        # 12. Short-message compression (tier 1, intensity-scaled)
        if self.on("struct_short_message_compression"):
            self._compress(segs, replace_span, full)

        # 13. Single-sentence composition (tier 1, fewer sentences — NOT shorter sentences)
        if self.on("struct_single_sentence") and self.level >= 2:
            self._join_sentences(segs, replace_span, full)

        # 14. Verbless fragments (tier 1, optional, heavy only)
        if self.on("struct_verbless_fragments") and self.level >= 3:
            self._fragmentize(segs, replace_span, full)

        # 15. Imperative openings (tier 3, opt-in, only if source already imperative)
        if self.on("experimental_imperative_openings") and self.level >= 3:
            self._imperative(segs, replace_span, full)

        # 16. Question-only selection (tier 2, BB, never fabricates questions)
        if self.on("bb_question_only_selection") and self.level >= 3:
            self._question_only(segs, replace_span, full)

        result = full()
        return {
            "original": original,
            "transformed": result,
            "profile": self.profile,
            "intensity": self.intensity,
            "seed": self.seed,
            "changes": [c.to_dict() for c in self.changes],
            "enabled_rules": sorted(k for k, v in self.enabled.items() if v),
            "stats": {
                "original_chars": len(original),
                "transformed_chars": len(result),
                "change_count": len(self.changes),
            },
        }

    def _compress(self, segs, replace_span, full):
        text = full()
        patterns = list(FILLERS_LIGHT)
        if self.level >= 2:
            patterns += FILLERS_MEDIUM
        if self.level >= 3:
            patterns += FILLERS_HEAVY
        for pat in patterns:
            text = full()
            rx = re.compile(pat, 0 if pat in FILLERS_LIGHT else re.I)
            m = rx.search(text)
            if not m:
                continue
            # Never edit inside a protected atom: check span kind coverage.
            start, end = m.span()
            pos = 0
            kinds = []
            for s in segs:
                a, b = pos, pos + len(s["text"])
                if b > start and a < end:
                    kinds.append(s["kind"])
                pos = b
            if any(k not in ("word", "space", "punct", "changed") for k in kinds):
                continue
            low = m.group(0).strip().lower().rstrip(",")
            repl = FILLER_REPLACEMENTS.get(low, "")
            # Map char span back to segment indices.
            si = sj = None
            pos = 0
            for idx, s in enumerate(segs):
                a, b = pos, pos + len(s["text"])
                if si is None and b > start:
                    si = idx
                if b >= end:
                    sj = idx + 1
                    break
                pos = b
            if si is None or sj is None:
                continue
            new_seg = (repl + " ") if repl else ""
            before = "".join(s["text"] for s in segs[si:sj])
            if before != new_seg:
                segs[si:sj] = [{"text": new_seg, "kind": "changed", "rule": "struct_short_message_compression"}]
                self.log("struct_short_message_compression", before, new_seg)

    def _join_sentences(self, segs, replace_span, full):
        text = full()
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        if len(sentences) < 2:
            return
        p = 0.55 if self.level == 2 else 0.85
        out = []
        for i, sent in enumerate(sentences):
            if i > 0 and self.rng.random() < p:
                prev = sentences[i - 1]
                if (prev.endswith(".") and not prev.endswith(("?", "!"))
                        and not sent.startswith(("But", "However", "Although", "Otherwise", "Yet"))
                        and len(prev) + len(sent) < 220 and " not " not in sent.lower() and " if " not in sent.lower()):
                    joiner = "; " if len(prev) > 45 else ", "
                    # Remove only the internal sentence boundary, preserve final punctuation.
                    combined = out[-1].rstrip(".!?") + joiner + sent
                    self.log("struct_single_sentence", out[-1] + " " + sent, combined)
                    out[-1] = combined
                    continue
            out.append(sent)
        joined = " ".join(out)
        if joined != text.strip():
            # Replace entire non-protected segment run only if no protected atoms exist.
            if all(s["kind"] in ("word", "space", "punct", "changed") for s in segs):
                segs[:] = [{"text": joined, "kind": "changed", "rule": "struct_single_sentence"}]
            else:
                self.changes = [c for c in self.changes if c.rule_id != "struct_single_sentence"]

    def _fragmentize(self, segs, replace_span, full):
        text = full().strip()
        if len(text) > 90 or any(k not in ("word", "space", "punct", "changed") for k in (s["kind"] for s in segs)):
            return
        patterns = [
            (r"^(?:The|A|This)\s+([A-Za-z][A-Za-z ]{1,28}?)\s+is\s+(tomorrow|today|tonight|next \w+|on \w+|at \w+|in \w+|fine|ready|ok|okay|good|possible|confirmed|clear|set)\.?$", r"\1 \2"),
            (r"^That\s+(?:sounds|seems|looks)\s+like\s+(?:a|an)?\s*([A-Za-z][A-Za-z -]{1,28}?)\.?$", r"\1"),
            (r"^The\s+([A-Za-z]+)\s+is\s+(confirmed|approved|ready|scheduled|cancelled|canceled)\.?$", r"\1 \2"),
            (r"^(Yes|No|OK|Okay|Sure|Right|Correct|Thanks|Fine)\.?$", None),
        ]
        for rx, repl in patterns:
            m = re.match(rx, text, re.I)
            if not m:
                continue
            if repl:
                out = re.sub(rx, repl, text, flags=re.I).strip()
            else:
                out = m.group(1).lower() if m.group(1).lower() != "ok" else "ok"
            if out and out != text and self.rng.random() < 0.5:
                segs[:] = [{"text": out, "kind": "changed", "rule": "struct_verbless_fragments"}]
                self.log("struct_verbless_fragments", text, out)
            return

    def _imperative(self, segs, replace_span, full):
        text = full()
        rx = re.compile(r"^(?:Could you|Would you|Can you)\s+(?:please\s+)?(call|send|check|tell|get|ask|take|let|look|email|confirm)\b", re.I)
        m = rx.match(text)
        if m and self.rng.random() < 0.6:
            verb = m.group(1)
            out = (verb[0].upper() + verb[1:]) + text[m.end():]
            segs[:] = [{"text": out, "kind": "changed", "rule": "experimental_imperative_openings"}]
            self.log("experimental_imperative_openings", text[:m.end()], verb)

    def _question_only(self, segs, replace_span, full):
        """Keep only short question sentences when no factual statement is lost."""
        text = full().strip()
        parts = re.split(r"(?<=[.!?])\s+", text)
        if len(parts) < 2:
            return
        questions = [p for p in parts if p.endswith("?")]
        statements = [p for p in parts if not p.endswith("?")]
        if not questions or statements:
            return  # never drop factual statements
        if all(len(q) <= 60 for q in questions) and self.rng.random() < PROFILE_RATES[self.profile]["question_only"] * 2:
            out = " ".join(questions)
            segs[:] = [{"text": out, "kind": "changed", "rule": "bb_question_only_selection"}]
            self.log("bb_question_only_selection", text, out)


def transform(text: str, profile: str = "core", intensity: str = "medium",
              seed: int = 2008, features: dict[str, bool] | None = None) -> dict:
    return Transformer(profile=profile, intensity=intensity, seed=seed, features=features).transform(text)


if __name__ == "__main__":
    sample = "Hi there, I just wanted to let you know that the meeting is tomorrow. Please call me when you have a chance, we should discuss it! Thank you."
    for prof in ("core", "yahoo", "blackberry", "experimental"):
        r = transform(sample, profile=prof, intensity="medium", seed=42)
        print(f"[{prof}] {r['transformed']}")
        print("  changes:", [(c["rule_id"], c["before"], c["after"]) for c in r["changes"]])
