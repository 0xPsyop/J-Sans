#!/usr/bin/env python3
"""Dump Python engine outputs for cross-engine parity checking."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src" / "transformation_engine"))
from engine import transform

fixtures = json.loads((ROOT / "tests" / "fixtures" / "sentences.json").read_text(encoding="utf-8"))
texts = [t for items in fixtures["categories"].values() for t in items]

cases = []
for profile in ("core", "yahoo", "blackberry", "experimental"):
    for intensity in ("light", "medium", "heavy"):
        for seed in (42, 2008):
            for idx, text in enumerate(texts):
                r = transform(text, profile=profile, intensity=intensity, seed=seed)
                cases.append({
                    "profile": profile, "intensity": intensity, "seed": seed, "idx": idx,
                    "original": text, "transformed": r["transformed"],
                    "rules": [c["rule_id"] for c in r["changes"]],
                })
out = ROOT / "tests" / "transformations" / "python_outputs.json"
out.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
print(f"wrote {len(cases)} Python engine outputs to {out}")
