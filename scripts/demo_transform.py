#!/usr/bin/env python3
"""Print sample transformations for manual inspection of profile distinctiveness."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "transformation_engine"))
from engine import transform

EXAMPLES = [
    "Hi there, I just wanted to let you know that the meeting is tomorrow. Please call me when you have a chance, we should discuss it! Thank you.",
    "I'm in town tomorrow, don't worry about the schedule, let's meet at noon.",
    "Dear Mr. Smith, I hope this email finds you well. In order to move forward, we need your confirmation before Friday.",
    "The meeting is tomorrow morning.",
    "no, we should discuss this right away",
    "Are you free tomorrow? Can you send the papers today?",
]

for text in EXAMPLES:
    print("IN :", text)
    for profile in ("core", "yahoo", "blackberry", "experimental"):
        r = transform(text, profile=profile, intensity="medium", seed=2008)
        print(f"  {profile:12s}: {r['transformed']}")
        print("    rules:", sorted({c['rule_id'] for c in r['changes']}))
    print()
