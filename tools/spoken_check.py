#!/usr/bin/env python3
"""Count how real speakers said a word, before adding it to the skill.

    python3 tools/spoken_check.py ಕೆಲಸ ಕೆಲ್ಸ ಕಡಿಮೆ ಕಡ್ಮೆ

Reads corpus/indicvoices_kn.tsv (not in git): the "exactly as spoken" transcripts of unscripted
Kannada clips from IndicVoices (AI4Bharat, CC BY 4.0, https://huggingface.co/datasets/ai4bharat/IndicVoices),
columns scenario, district, area, spoken, textbook. Counts are words, not speakers.
"""
import collections, csv, re, sys, unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "corpus" / "indicvoices_kn.tsv"
SOUTH = {"Bangalore Urban", "Bangalore Rural", "Tumkur", "Kolar", "Chikkaballapur", "Mysore", "Mandya",
         "Chamarajanagar", "Hassan", "Ramanagara"}

if __name__ == "__main__":
    if len(sys.argv) < 2 or not DATA.exists():
        sys.exit(__doc__)
    south, blr = collections.Counter(), collections.Counter()
    with DATA.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["scenario"] == "Read" or r["district"] not in SOUTH:
                continue
            words = re.findall("[ಀ-೿‌‍]+", unicodedata.normalize("NFC", r["spoken"]))
            south.update(words)
            if r["district"].startswith("Bangalore"):
                blr.update(words)
    print("word\tBengaluru + Old Mysore\tBengaluru only")
    for w in sys.argv[1:]:
        w = unicodedata.normalize("NFC", w)
        print(f"{w}\t{south[w]}\t{blr[w]}")
