#!/usr/bin/env python3
"""HarfBuzz shaping tests for every OpenType smart feature on real font binaries."""
import io
import json
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
BIN = ROOT / "font" / "binaries"
RULES = ROOT / "rules"

FORMATS = [
    "EpsteinSans-Regular.ttf",
    "EpsteinSans-Regular.otf",
    "EpsteinSans-Regular.woff2",
    "EpsteinSans-Bold.ttf",
]

_cache = {}


def visual(path: Path, text: str, features: dict | None = None) -> str:
    key = str(path)
    if key not in _cache:
        f = TTFont(path)
        # HarfBuzz consumes sfnt (TTF/OTF) bytes; decompress WOFF2 first.
        if f.flavor == "woff2":
            f.flavor = None
            buf = io.BytesIO()
            f.save(buf)
            raw = buf.getvalue()
            f = TTFont(io.BytesIO(raw))
        else:
            raw = path.read_bytes()
        rev = {}
        for cp, g in f.getBestCmap().items():
            rev.setdefault(g, chr(cp))
        _cache[key] = (f, hb.Font(hb.Face(raw)), rev)
    f, font, rev = _cache[key]
    feats = {"calt": 0, "ss01": 0, "ss02": 0, "ss03": 0, "ss04": 0, "ss05": 0, "liga": 0}
    feats.update(features or {})
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, feats)
    out = []
    for info in b.glyph_infos:
        g = f.getGlyphName(info.codepoint)
        assert not g.endswith(".box"), f"hidden substitution box leaked: {g}"
        if g == "eps.zwspace":
            continue
        if g.endswith(".lc"):
            base = g[:-3]
            assert base in rev, g
            out.append(rev[base].lower())
        elif g in rev:
            out.append(rev[g])
        else:
            out.append(f"<{g}>")
    return "".join(out)


@pytest.mark.parametrize("fmt", FORMATS)
def test_core_calt_lowercase_message_openings(fmt):
    p = BIN / fmt
    assert visual(p, "The meeting is tomorrow", {"calt": 1}) == "the meeting is tomorrow"
    assert visual(p, "The meeting is tomorrow", {}) == "The meeting is tomorrow"
    # Only message opening, not sentence openings with calt alone.
    assert visual(p, "Hello. We should go", {"calt": 1}) == "hello. We should go"
    # Protected proper nouns, acronyms, titles, standalone I.
    assert visual(p, "Monday morning is fine", {"calt": 1}) == "Monday morning is fine"
    assert visual(p, "NASA meeting is fine", {"calt": 1}) == "NASA meeting is fine"
    assert visual(p, "Dr. Smith will call", {"calt": 1}) == "Dr. Smith will call"
    assert visual(p, "I am here", {"calt": 1}) == "I am here"
    assert visual(p, "New York tomorrow", {"calt": 1}) == "New York tomorrow"


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss01_stable_sentence_openings(fmt):
    p = BIN / fmt
    assert visual(p, "Hello. We should go tomorrow.", {"calt": 1, "ss01": 1}) == "hello. we should go tomorrow."
    assert visual(p, "Are you free? Can you send it?", {"calt": 1, "ss01": 1}) == "are you free? can you send it?"
    assert visual(p, "Monday morning. Tuesday afternoon.", {"calt": 1, "ss01": 1}) == "Monday morning. Tuesday afternoon."
    assert visual(p, "NASA report. Google reply.", {"calt": 1, "ss01": 1}) == "NASA report. Google reply."


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss02_yahoo_double_comma_and_spacing(fmt):
    p = BIN / fmt
    assert visual(p, "no, we should discuss this", {"ss02": 1}) == "no,, we should discuss this"
    # Shorter rule applies where the word,,word replacement position does not.
    assert visual(p, "no, The meeting is tomorrow", {"ss02": 1}) == "no , The meeting is tomorrow"
    assert visual(p, "3.14 is pi", {"ss02": 1}) == "3.14 is pi"
    assert visual(p, "hello,world", {"ss02": 1}) == "hello,world"


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss03_blackberry_supported_contractions(fmt):
    p = BIN / fmt
    for typed, expected in [
        ("I'm here", "Im here"), ("i'm here", "im here"),
        ("don't worry", "dont worry"), ("Don't worry", "Dont worry"),
        ("let's meet", "lets meet"), ("Let's meet", "Lets meet"),
        ("that's fine", "thats fine"), ("I've sent it", "Ive sent it"),
        ("couldn't talk", "couldnt talk"), ("didn't call", "didnt call"),
        ("doesn't work", "doesnt work"), ("you've got it", "youve got it"),
    ]:
        assert visual(p, typed, {"ss03": 1}) == expected, typed
    # Protected homographs and ambiguous forms.
    for protected in ["it's fine", "we're ready", "can't talk", "I'd prefer", "I'll call", "won't work", "the dog's food"]:
        assert visual(p, protected, {"ss03": 1}) == protected, protected


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss04_all_73_verified_deviations_imported(fmt):
    p = BIN / fmt
    spelling = json.loads((RULES / "spelling_deviations.json").read_text(encoding="utf-8"))
    assert len(spelling["verified_entries"]) == 73
    tested = 0
    for canonical, entries in spelling["canonical_to_deviations"].items():
        best = max(entries, key=lambda e: (e["distinct_texts"], e["ep_occurrences"]))
        expected = best["token"]
        # Word-boundary guards on all single-word canonicals.
        if " " not in canonical:
            got = visual(p, canonical, {"ss04": 1})
            assert got == expected, f"{canonical} -> {got}, expected {expected}"
            assert visual(p, "x" + canonical + "y", {"ss04": 1}) == "x" + canonical + "y", canonical
            tested += 1
    assert tested >= 65


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss04_excludes_non_verified_candidates(fmt):
    p = BIN / fmt
    # Category 3 legitimate, category 2 insufficient, category 4 false positives, category 5 uncertain.
    for excluded in ["geneve", "abily", "adamant", "docl", "addiction", "goin", "woth", "obviousy"]:
        assert visual(p, excluded, {"ss04": 1}) == excluded, excluded
    # Longest contextual match first: 'statements' must not be matched by 'statement'.
    assert visual(p, "statements", {"ss04": 1}) == "statments"
    assert visual(p, "statement", {"ss04": 1}) == "statment"


@pytest.mark.parametrize("fmt", FORMATS)
def test_ss05_experimental_punctuation(fmt):
    p = BIN / fmt
    assert visual(p, "call me.. when free", {"ss05": 1}) == "call me.. when free"
    assert visual(p, "call me, when free", {"ss05": 1}) == "call me,when free"
    assert visual(p, "3.14 is pi", {"ss05": 1}) == "3.14 is pi"
    # Double periods are not triggered in very short messages by default in the transformer;
    # the font's contextual rule works on any mid-sentence lowercase continuation.


def test_unaffected_text_and_determinism():
    p = BIN / "EpsteinSans-Regular.ttf"
    all_on = {"calt": 1, "ss01": 1, "ss02": 1, "ss03": 1, "ss04": 1, "ss05": 1}
    plain = "0123456789 $€£¥ +-×÷=()[]{} ©®™ — – … •"
    assert visual(p, plain, all_on) == plain
    for text in ["The meeting is tomorrow, we should discuss it", "no, we should discuss this", "I'm absolutely available tomorrow"]:
        assert visual(p, text, all_on) == visual(p, text, all_on)


def test_variable_font_shaping():
    p = BIN / "EpsteinSans[wght].ttf"
    f = TTFont(p)
    font = hb.Font(hb.Face(p.read_bytes()))
    font.set_variations({"wght": 700})
    b = hb.Buffer()
    b.add_str("The meeting is tomorrow")
    b.guess_segment_properties()
    hb.shape(font, b, {"calt": 1, "ss01": 1})
    assert f.getGlyphName(b.glyph_infos[0].codepoint) == "T.lc"
