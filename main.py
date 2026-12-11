#!/usr/bin/env python3
"""Sauvage at Home: a deterministic DIY perfume-formula composer.

Fresh architecture: a formula ledger (notes -> drops), a dilution
calculator (concentrate -> eau de toilette strength), an ordered
step sequencer, and a gate validator. Pure stdlib, no network,
no clock, no randomness: the same ledger always renders the
same recipe, byte for byte.
"""

import os
import sys

# ---------------------------------------------------------------- ledger
# One row per material: phase, drops of essential oil / aroma chemical,
# and the job it does in the blend. Drops are the home blender's unit:
# 1 drop ~= 0.05 ml, so the whole concentrate is ~2.2 ml.
NOTES = [
    ("top",   "Calabrian bergamot", 12, "bright citrus opening"),
    ("heart", "Sichuan pepper",      4, "tingling spice"),
    ("heart", "lavender",           10, "clean floral heart"),
    ("heart", "star anise",          3, "sweet liquorice lift"),
    ("base",  "ambroxan",            6, "warm mineral musk"),
    ("base",  "vanilla absolute",    8, "soft sweet depth"),
]

MACERATION_DAYS = 28          # concentrate rests, shaken daily
REST_DAYS = 7                 # after dilution, before first wear
TARGET_STRENGTH_PCT = 12      # eau de toilette strength
CONCENTRATE_ML = 12.0         # concentrate used per bottle
ALCOHOL_ML = 88.0             # perfumer's alcohol (190 proof)

SAFETY = [
    "Patch test: dab the diluted blend on your inner arm, wait 24 hours; stop if skin reddens or itches.",
    "Alcohol is flammable: no open flame, mix away from heat, and work with the window open for ventilation.",
    "Store in a dark glass bottle, cool and dark, labelled, away from children.",
]


# ------------------------------------------------------------- calculator
def concentrate_ml(rows):
    """Total concentrate volume from the ledger (1 drop ~= 0.05 ml)."""
    return round(sum(drops for _, _, drops, _ in rows) * 0.05, 2)


def strength_pct(conc_ml, alcohol_ml):
    return round(100.0 * conc_ml / (conc_ml + alcohol_ml))


# --------------------------------------------------------------- sequencer
def render(rows):
    lines = ["SAUVAGE AT HOME - DIY INSPIRED-BY RECIPE (not the commercial formula)"]
    lines.append("")
    for phase in ("top", "heart", "base"):
        members = [r for r in rows if r[0] == phase]
        parts = ", ".join(f"{name} {drops} drops ({job})" for _, name, drops, job in members)
        lines.append(f"{phase.upper()}: {parts}.")
    lines.append("")
    lines.append(
        f"MIX: in a dark glass bottle, add the base notes first, then the heart, "
        f"then the top; swirl, do not shake hard. Concentrate: "
        f"{concentrate_ml(rows)} ml from {sum(d for *_, d, _ in rows)} drops."
    )
    lines.append(
        f"MACERATE: cap and rest {MACERATION_DAYS} days in the dark, swirling once a day."
    )
    lines.append(
        f"DILUTE: mix {CONCENTRATE_ML:g} ml concentrate with {ALCOHOL_ML:g} ml "
        f"perfumer's alcohol for a {strength_pct(CONCENTRATE_ML, ALCOHOL_ML)}% "
        f"eau de toilette; rest {REST_DAYS} more days, then chill and filter if cloudy."
    )
    lines.append("")
    lines.append("SAFETY: " + " ".join(SAFETY))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------- gate
REQUIRED_WORDS = [
    "bergamot", "Sichuan pepper", "lavender", "star anise",
    "ambroxan", "vanilla", "Patch test", "flammable", "ventilation",
]


def gate(text):
    if not (1 <= len(text) <= 1000):
        raise SystemExit(f"gate: recipe is {len(text)} chars, must be 1-1000")
    if not text.strip():
        raise SystemExit("gate: recipe is blank")
    missing = [w for w in REQUIRED_WORDS if w not in text]
    if missing:
        raise SystemExit(f"gate: missing required words: {missing}")
    if "MACERATE" not in text or "DILUTE" not in text:
        raise SystemExit("gate: maceration/dilution step missing")


def main(argv):
    text = render(NOTES)
    gate(text)
    out = argv[1] if len(argv) > 1 else "/output/entry.txt"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return text


if __name__ == "__main__":
    main(sys.argv)
