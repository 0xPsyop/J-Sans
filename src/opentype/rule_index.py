#!/usr/bin/env python3
"""Single source of truth for helper glyphs and substitution ordering.

Both the UFO builder (which creates hidden display glyphs in the editable source)
and the feature generator (which emits Adobe feature syntax) consume this module,
so glyph names, rule ordering and copy sources can never drift apart.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RULES = ROOT / "rules"

EXTRA_CASE_PAIRS = {
    "Agrave": "agrave", "Aacute": "aacute", "Acircumflex": "acircumflex",
    "Atilde": "atilde", "Adieresis": "adieresis", "Aring": "aring",
    "Ccedilla": "ccedilla", "Egrave": "egrave", "Eacute": "eacute",
    "Ecircumflex": "ecircumflex", "Edieresis": "edieresis", "Igrave": "igrave",
    "Iacute": "iacute", "Icircumflex": "icircumflex", "Idieresis": "idieresis",
    "Ntilde": "ntilde", "Ograve": "ograve", "Oacute": "oacute",
    "Ocircumflex": "ocircumflex", "Otilde": "otilde", "Odieresis": "odieresis",
    "Oslash": "oslash", "Ugrave": "ugrave", "Uacute": "uacute",
    "Ucircumflex": "ucircumflex", "Udieresis": "udieresis", "Yacute": "yacute",
    "Germandbls": "germandbls",
}


def load_json(name: str):
    return json.loads((RULES / name).read_text(encoding="utf-8"))


def glyphs_for(text: str, cmap: dict[int, str]) -> list[str] | None:
    out = []
    for ch in text:
        if ch in ("'", "’"):
            g = cmap.get(ord("'")) or cmap.get(ord("’"))
        else:
            g = cmap.get(ord(ch))
        if g is None:
            return None
        out.append(g)
    return out


def case_pairs(cmap: dict[int, str]) -> list[tuple[str, str]]:
    uc = {chr(cp): g for cp, g in cmap.items()}
    pairs = []
    seen = set()
    for k, v in EXTRA_CASE_PAIRS.items():
        if k in uc and v in uc and k not in seen:
            pairs.append((uc[k], uc[v]))
            seen.add(k)
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if c in uc and c.lower() in uc and c not in seen:
            pairs.append((uc[c], uc[c.lower()]))
            seen.add(c)
    return pairs


def contraction_variants(cmap: dict[int, str]) -> list[dict]:
    style = load_json("style_rules.json")
    entries = [c for c in style["contraction_forms"] if c["supported_for_substitution"]]
    entries.sort(key=lambda c: -len(c["canonical"]))
    out = []
    for idx, c in enumerate(entries):
        canonical = c["canonical"]
        plain = c["plain"]
        for j, cap in enumerate((False, True)):
            src = (canonical[0].upper() + canonical[1:]) if cap else canonical
            dst = (plain[0].upper() + plain[1:]) if cap else plain
            gs = glyphs_for(src, cmap)
            de = glyphs_for(dst, cmap)
            if gs and de:
                out.append({
                    "tag": f"bb_contr_{idx}_{j}",
                    "src": gs,
                    "dst": de,
                    "canonical": src,
                    "plain": dst,
                    "ep_plain": c["ep_plain"],
                    "ep_plain_rate": c["ep_plain_rate"],
                    "oc_plain_rate": c["oc_plain_rate"],
                })
    return out


def spelling_variants(cmap: dict[int, str]) -> list[dict]:
    spelling = load_json("spelling_deviations.json")
    canonicals = spelling["canonical_to_deviations"]
    ordered = sorted(canonicals.items(), key=lambda kv: -len(kv[0]))
    out = []
    for idx, (canonical, entries) in enumerate(ordered):
        gs = glyphs_for(canonical, cmap)
        best = max(entries, key=lambda e: (e["distinct_texts"], e["ep_occurrences"]))
        de = glyphs_for(best["token"], cmap)
        if not gs or not de:
            continue
        out.append({
            "tag": f"spell_{idx:03d}",
            "src": gs,
            "dst": de,
            "canonical": canonical,
            "token": best["token"],
            "distinct_texts": best["distinct_texts"],
            "ep_occurrences": best["ep_occurrences"],
            "all_verified_variants": [e["token"] for e in entries],
        })
    return out


def helper_glyph_specs(cmap: dict[int, str]) -> dict[str, str | None]:
    """Return {helper_glyph_name: glyph_to_copy_from_or_None}.

    Helper glyphs are hidden (not in cmap) and only reachable via GSUB.
    """
    specs: dict[str, str | None] = {}
    for u, l in case_pairs(cmap):
        specs[f"{u}.lc"] = l
    for v in contraction_variants(cmap):
        specs[f"{v['tag']}.box"] = v["src"][0]
    for v in spelling_variants(cmap):
        specs[f"{v['tag']}.box"] = v["src"][0]
    specs["eps.zwspace"] = None
    return specs


def fea_escape(glyph: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9_.-]+", glyph):
        return glyph
    return "\\" + glyph
