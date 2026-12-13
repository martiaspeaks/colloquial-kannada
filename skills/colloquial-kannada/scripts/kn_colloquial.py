#!/usr/bin/env python3
"""Colloquial (spoken) Kannada toolkit.

Subcommands
  lint       flag bookish forms and suggest spoken ones (exit 1 if any found with --strict)
  convert    rewrite written Kannada into spoken Bengaluru-register Kannada (rule-based)
  normalize  clean STT output: unify spelling variants, optionally map to approximate formal
  roman      transliterate Kannada script to Latin (plain or chat/Kanglish style)
  test       run the bundled regression cases in tests/cases.tsv

All commands read a file argument or stdin and write stdout.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REF = ROOT / "references"

KCH = "ಀ-೿‌‍"
K = f"[{KCH}]"
SOW = f"(?<![{KCH}])"  # start of Kannada word
EOW = f"(?![{KCH}])"   # end of Kannada word
C = "[ಕ-ಹೞ]"  # consonant letters ಕ..ಹ, ೞ

LEVELS = {"neutral": 0, "casual": 1, "mix": 2}

# Nouns that end in consonant+ಲು but are not purpose infinitives.
LU_EXCEPTIONS = {"ಹಗಲು", "ತೊಗಲು", "ಮೊದಲು", "ಬದಲು", "ಕೂದಲು", "ಒಡಲು", "ತೊದಲು", "ಕಡಲು", "ನವಿಲು", "ಸಾಲು"}


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


# ---------------------------------------------------------------- lexicon

def load_lexicon(max_level: str):
    rows = []
    path = REF / "lexicon.tsv"
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if not r.get("formal") or not r.get("spoken"):
                continue
            if r["formal"] == r["spoken"]:
                continue
            lvl = r.get("level", "neutral").strip() or "neutral"
            if LEVELS.get(lvl, 0) > LEVELS[max_level]:
                continue
            rows.append((nfc(r["formal"].strip()), nfc(r["spoken"].strip()), r.get("kind", "word").strip() or "word"))
    # longest first so phrases beat single words
    rows.sort(key=lambda x: -len(x[0]))
    compiled = []
    for formal, spoken, kind in rows:
        if kind == "prefix":
            pat = re.compile(SOW + re.escape(formal))
        elif kind == "preword":  # only when another Kannada word follows
            pat = re.compile(SOW + re.escape(formal) + f"(?= (?!ಅಂತ{EOW}|ಅಂದ್ರೆ{EOW}){K})")
        else:
            pat = re.compile(SOW + re.escape(formal) + EOW)
        compiled.append((pat, spoken))
    return compiled


def apply_lexicon(text: str, lex) -> str:
    for pat, spoken in lex:
        text = pat.sub(spoken, text)
    return text


# ---------------------------------------------------------------- morphology rules
# Order matters. Each rule: (pattern, replacement).

def _r(p, s):
    return (re.compile(p), s)


def _lu_purpose(m: re.Match) -> str:
    word = m.group(0)
    if word in LU_EXCEPTIONS:
        return word
    return word[:-2] + "ಕ್"


PRE_RULES = [
    # phrase fusions, applied before the lexicon (which maps a bare ನಂತರ → ಆಮೇಲೆ)
    _r(f"ದ (?:ನಂತರ|ಮೇಲೆ|ಬಳಿಕ){EOW}", "ದ್ಮೇಲೆ"),
    _r(f"ದನಂತರ{EOW}", "ದ್ಮೇಲೆ"),
    _r(f"({C})ುವ ಮೊದಲು{EOW}", r"\1ಕ್ ಮುಂಚೆ"),
    _r(f"({C})ುವುದಕ್ಕೆ ಮುಂಚೆ{EOW}", r"\1ಕ್ ಮುಂಚೆ"),
]

MORPH_RULES = [
    # --- -ಇಯು / -ಎಯು stems: ಕುಡಿಯುತ್ತೇನೆ → ಕುಡೀತೀನಿ
    _r(f"[ಿೆ]ಯುತ್ತ(?!ೆ{EOW}|ದೆ)", "ೀತ"),
    # --- generic -ುತ್ತ- contraction (consonant must not be word-initial: protects ಸುತ್ತು)
    _r(f"(?<={K})({C})ುತ್ತ(?!ೆ{EOW}|ದೆ)", r"\1್ತ"),
    # --- 3rd (kept uncontracted) neuter present: ಆಗುತ್ತದೆ → ಆಗುತ್ತೆ ; question ಆಗುತ್ತದೆಯೇ → ಆಗುತ್ತಾ
    _r(f"ುತ್ತದೆಯೇ{EOW}", "ುತ್ತಾ"),
    _r(f"ುತ್ತದೆಯಾ{EOW}", "ುತ್ತಾ"),
    _r(f"ುತ್ತದೆ{EOW}", "ುತ್ತೆ"),


    # --- present endings after contraction
    _r(f"(?<=[್ೀ])ತೇನೆ{EOW}", "ತೀನಿ"),
    _r(f"(?<=[್ೀ])ತೇವೆ{EOW}", "ತೀವಿ"),
    _r(f"(?<=[್ೀ])ತೀಯೆ{EOW}", "ತೀಯ"),

    # --- ಇದ್ದ- family (progressive, perfect, ಇರು)
    _r(f"ದ್ದೇನೆ{EOW}", "ದೀನಿ"),
    _r(f"ದ್ದೇವೆ{EOW}", "ದೀವಿ"),
    _r(f"ದ್ದೀಯೆ{EOW}", "ದೀಯ"),
    _r(f"ದ್ದೀಯ(ಾ?){EOW}", r"ದೀಯ\1"),
    _r(f"ದ್ದಾನೆ{EOW}", "ದಾನೆ"),
    _r(f"ದ್ದಾಳೆ{EOW}", "ದಾಳೆ"),
    _r(f"ದ್ದಾರೆ{EOW}", "ದಾರೆ"),
    _r(f"ದ್ದೀರಿ{EOW}", "ದೀರಿ"),
    _r(f"ದ್ದೀರಾ{EOW}", "ದೀರಾ"),
    _r(f"ದೆಯೇ{EOW}", "ದ್ಯಾ"),
    _r(f"ದೆಯಾ{EOW}", "ದ್ಯಾ"),

    # --- past
    _r(f"(?<={K})ದೆನು{EOW}", "ದೆ"),
    _r(f"(?<={K})ದನು{EOW}", "ದ"),
    _r(f"(?<={K})ದಳು{EOW}", "ದ್ಳು"),
    _r(f"(?<={K})ದೆವು{EOW}", "ದ್ವಿ"),
    _r(f"(?<={K})ದಿರಿ{EOW}", "ದ್ರಿ"),
    _r(f"(?<={K})(ದ|ಟ್ಟ|ತ್ತ|ಂಡ|ಂತ)ರ([ುೊ]){EOW}", r"\1್ರ\2"),  # ಮಾಡಿದರು/ಮಾಡಿದರೆ/ಆದರೂ
    _r(f"ಯಿತು{EOW}", "ಯ್ತು"),
    _r(f"ಯಿತ[ೇಾ]{EOW}", "ಯ್ತಾ"),
    _r(f"(?<={K})ಿಬಿ([ಡಟ])", r"್ಬಿ\1"),  # ಮಾಡಿಬಿಟ್ಟೆ → ಮಾಡ್ಬಿಟ್ಟೆ

    # --- ಕೊಳ್ಳು compounds
    _r(f"(?<={K})({C})ಿಕ([ೊೋ])", r"\1್ಕ\2"),

    # --- verbal nouns, participles, negative future
    _r(f"({C})ುವುದಿಲ್ಲ{EOW}", r"\1ಲ್ಲ"),
    _r(f"({C})ುವುದರಿಂದ{EOW}", r"\1ೋದ್ರಿಂದ"),
    _r(f"({C})ುವುದಕ್ಕೆ{EOW}", r"\1ಕ್"),
    _r(f"({C})ುವುದನ್ನು{EOW}", r"\1ೋದನ್ನ"),
    _r(f"({C})ುವುದರ{EOW}", r"\1ೋದರ"),
    _r(f"({C})ುವುದೇ{EOW}", r"\1ೋದೇ"),
    _r(f"({C})ುವುದು{EOW}", r"\1ೋದು"),
    _r(f"({C})ುವಾಗ{EOW}", r"\1ೋವಾಗ"),
    _r(f"({C})ುವವನು{EOW}", r"\1ೋನು"),
    _r(f"({C})ುವವಳು{EOW}", r"\1ೋಳು"),
    _r(f"({C})ುವವರು{EOW}", r"\1ೋರು"),
    _r(f"(?<={K})({C})ುವ{EOW}", r"\1ೋ"),

    # --- purpose infinitive: ಮಾಡಲು / ಮಾಡಲಿಕ್ಕೆ / ಮಾಡೋಕೆ → ಮಾಡಕ್ (half k, no ಕೆ)
    _r(f"({C})ಲಿಕ್ಕೆ{EOW}", r"\1ಕ್"),
    _r(f"({C})ೋಕೆ{EOW}", r"\1ಕ್"),

    # --- negative past, modals
    _r(f"(?<={K})({C})ಲಿಲ್ಲ{EOW}", r"\1್ಲಿಲ್ಲ"),
    _r(f"(?<={K})({C})ಬೇಕ", r"\1್ಬೇಕ"),
    _r(f"(?<={K})({C})ಬೇಡ", r"\1್ಬೇಡ"),
    _r(f"(?<={K})({C})ಬಹುದು{EOW}", r"\1್ಬೋದು"),
    _r(f"(?<={K})({C})ಬಾರದು{EOW}", r"\1್ಬಾರ್ದು"),

    # --- case endings
    _r(f"(?<={K})({C})ವು{EOW}", r"\1"),         # nominative -ವು: ತಂಡವು → ತಂಡ (protects ನಾವು/ನೀವು/ಹಾವು)
    _r(f"ೆಯಲ್ಲಿ{EOW}", "ೇಲಿ"),
    _r(f"ೈಯಲ್ಲಿ{EOW}", "ೈಲಿ"),
    _r(f"(?<={K})({C})ಿನಲ್ಲಿ{EOW}", r"\1ಲ್ಲಿ"),
    _r(f"(?<={C})ನ್ನು{EOW}", "ನ್ನ"),            # accusative after an a-final noun
    _r(f"(?<={K})({C})ವನ್ನ{EOW}", r"\1ಾನ"),     # ಕೆಲಸವನ್ನ → ಕೆಲಸಾನ
    _r(f"ೆಯನ್ನ{EOW}", "ೇನ"),                     # ಮನೆಯನ್ನ → ಮನೇನ

    # --- dative pronouns lose the final -ೆ before another word: ನಿಮಿಗ್ ಕಾಲ್, ನಂಗ್ ಗೊತ್ತಿಲ್ಲ, ನಿಂಗ್ ಹೇಳ್ತೀನಿ
    _r(f"{SOW}(ನಿಮಿ|ನಮಿ|ನಂ|ನಿಂ)ಗೆ(?= {K})", r"\1ಗ್"),

    # --- clean-up: collapse doubled consonant before a contracted cluster, ನ್ತ → ಂತ
    _r(f"({C})್\\1್({C})", r"\1್\2"),
    _r("ನ್ತ", "ಂತ"),
]

# Casual-only fusions (skipped at --level neutral). ಮೀಟ್ರಿಲ್ಲ and ಮಾಡ್ ಗುರು are native-checked (Bengaluru, Dec 2026); the wider cases are extensions awaiting a native check.
VOCATIVES = "ಗುರು|ಮಗಾ|ಮಚ್ಚಾ|ಮಚ್ಚ|ಬ್ರೋ"
POLITE_IMPERATIVES = "ಮಾಡಿ|ಹೇಳಿ|ನೋಡಿ|ಕೊಡಿ|ಹೋಗಿ|ಕೇಳಿ|ಬಿಡಿ|ಓದಿ|ಹಾಕಿ|ಇಡಿ"
CASUAL_RULES = [
    # English noun in -ಅರ್ + ಇಲ್ಲ fuses and drops the ಅ: ಮೀಟರ್ ಇಲ್ಲ → ಮೀಟ್ರಿಲ್ಲ, ನಂಬರ್ ಇಲ್ವಾ → ನಂಬ್ರಿಲ್ವಾ.
    # The consonant before ರ್ must not start the word, so one-syllable ಸರ್ ಇಲ್ಲ stays.
    _r(f"(?<={K})({C})ರ್ ಇಲ್(ಲ|ವಾ){EOW}", r"\1್ರಿಲ್\2"),
    # A friend vocative (ಗುರು, ಮಗಾ) takes the bare ನೀನು imperative, never the polite -ಇ form:
    # ಫಾಲೋ ಮಾಡಿ ಗುರು → ಫಾಲೋ ಮಾಡ್ ಗುರು, ಬನ್ನಿ ಮಗಾ → ಬಾ ಮಗಾ.
    _r(f"{SOW}({'|'.join(w[:-1] for w in POLITE_IMPERATIVES.split('|'))})ಿ (?=(?:{VOCATIVES}){EOW})", r"\1್ "),
    _r(f"{SOW}ಬನ್ನಿ (?=(?:{VOCATIVES}){EOW})", "ಬಾ "),
]

LU_RULE = re.compile(f"{SOW}{K}*{C}ಲು{EOW}")


def convert_text(text: str, level: str = "casual") -> str:
    text = nfc(text)
    for pat, rep in PRE_RULES:
        text = pat.sub(rep, text)
    text = apply_lexicon(text, load_lexicon(level))
    for pat, rep in MORPH_RULES:
        text = pat.sub(rep, text)
    text = LU_RULE.sub(_lu_purpose, text)
    if LEVELS[level] >= LEVELS["casual"]:
        for pat, rep in CASUAL_RULES:
            text = pat.sub(rep, text)
    return text


# ---------------------------------------------------------------- lint

def lint_text(text: str, level: str):
    """Return list of (line_no, before, after) for spans that would change."""
    findings = []
    for i, line in enumerate(nfc(text).splitlines(), 1):
        conv = convert_text(line, level)
        if conv == line:
            continue
        a, b = line.split(" "), conv.split(" ")
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            findings.append((i, " ".join(a[i1:i2]), " ".join(b[j1:j2])))
    return findings


# ---------------------------------------------------------------- normalize (STT)

NORM_RULES = [
    _r(f"{SOW}(ನಿಮ|ನಮ)್ಗೆ{EOW}", r"\1ಿಗೆ"),          # ನಿಮ್ಗೆ → ನಿಮಿಗೆ
    _r(f"{SOW}(ನಿಮಿ|ನಮಿ|ನಂ|ನಿಂ)ಗೆ(?= {K})", r"\1ಗ್"),      # before a word → ನಿಮಿಗ್ / ನಂಗ್
    _r(f"({C})ೋಕೆ{EOW}", r"\1ಕ್"),   # ಮಾಡೋಕೆ → ಮಾಡಕ್
    _r(f"್ತಿನಿ{EOW}", "್ತೀನಿ"),
    _r(f"್ತಿವಿ{EOW}", "್ತೀವಿ"),
    _r(f"್ತೀನೀ{EOW}", "್ತೀನಿ"),
    _r(f"ದಿನಿ{EOW}", "ದೀನಿ"),
    _r(f"ದಿವಿ{EOW}", "ದೀವಿ"),
    _r(f"ದಿರಾ{EOW}", "ದೀರಾ"),
    _r(f"್ತಿರಾ{EOW}", "್ತೀರಾ"),
    _r(f"್ತಿಯಾ{EOW}", "್ತೀಯಾ"),
    _r(f"್ತಿಯ{EOW}", "್ತೀಯ"),
]

# approximate spoken → formal, for search/analytics. Lossy by design.
FORMAL_RULES = [
    _r(f"ಂತೀನಿ{EOW}", "ನ್ನುತ್ತೇನೆ"),
    _r(f"ೀತೀನಿ{EOW}", "ಿಯುತ್ತೇನೆ"),
    _r(f"್ತಿದೀನಿ{EOW}", "ುತ್ತಿದ್ದೇನೆ"),
    _r(f"್ತಿದೀವಿ{EOW}", "ುತ್ತಿದ್ದೇವೆ"),
    _r(f"್ತಿದೀಯ{EOW}", "ುತ್ತಿದ್ದೀಯ"),
    _r(f"್ತಿದೀರಿ{EOW}", "ುತ್ತಿದ್ದೀರಿ"),
    _r(f"್ತಿದೀರಾ{EOW}", "ುತ್ತಿದ್ದೀರಾ"),
    _r(f"್ತಿದಾನೆ{EOW}", "ುತ್ತಿದ್ದಾನೆ"),
    _r(f"್ತಿದಾಳೆ{EOW}", "ುತ್ತಿದ್ದಾಳೆ"),
    _r(f"್ತಿದಾರೆ{EOW}", "ುತ್ತಿದ್ದಾರೆ"),
    _r(f"್ತಿದೆ{EOW}", "ುತ್ತಿದೆ"),
    _r(f"್ತೀನಿ{EOW}", "ುತ್ತೇನೆ"),
    _r(f"್ತೀವಿ{EOW}", "ುತ್ತೇವೆ"),
    _r(f"್ತೀಯ(ಾ?){EOW}", r"ುತ್ತೀಯ\1"),
    _r(f"್ತೀರಿ{EOW}", "ುತ್ತೀರಿ"),
    _r(f"್ತೀರಾ{EOW}", "ುತ್ತೀರಾ"),
    _r(f"್ತಾನೆ{EOW}", "ುತ್ತಾನೆ"),
    _r(f"್ತಾಳೆ{EOW}", "ುತ್ತಾಳೆ"),
    _r(f"್ತಾರೆ{EOW}", "ುತ್ತಾರೆ"),
    _r(f"ುತ್ತೆ{EOW}", "ುತ್ತದೆ"),
    _r(f"ಿದೀನಿ{EOW}", "ಿದ್ದೇನೆ"),
    _r(f"ಿದಾರೆ{EOW}", "ಿದ್ದಾರೆ"),
    _r(f"ಿದಾನೆ{EOW}", "ಿದ್ದಾನೆ"),
    _r(f"{SOW}ಇದೀನಿ{EOW}", "ಇದ್ದೇನೆ"),
    _r(f"{SOW}ಇದೀರಾ{EOW}", "ಇದ್ದೀರಾ"),
    _r(f"{SOW}ಇದಾರೆ{EOW}", "ಇದ್ದಾರೆ"),
    _r(f"ೋದು{EOW}", "ುವುದು"),
    _r(f"ದ್ಮೇಲೆ{EOW}", "ದ ನಂತರ"),
    _r(f"(?<={K})ದ್ರ([ುೊ]){EOW}", r"ದರ\1"),
    _r(f"(?<={K})({C})ಲ್ಲ{EOW}", r"\1ುವುದಿಲ್ಲ"),  # ಬರಲ್ಲ → ಬರುವುದಿಲ್ಲ
    _r(f"ಯ್ತು{EOW}", "ಯಿತು"),
    _r(f"ಯ್ತಾ{EOW}", "ಯಿತೇ"),
    _r("್ಬೇಕ", "ಬೇಕ"),
    _r("್ಬೇಡ", "ಬೇಡ"),
    _r(f"್ಬೋದು{EOW}", "ಬಹುದು"),
    _r(f"(?<={K})್ಲಿಲ್ಲ{EOW}", "ಲಿಲ್ಲ"),
    _r("್ಕೊ", "ಿಕೊ"),
]


# spoken words that are ordinary words too; never reverse-map them
AMBIGUOUS_SPOKEN = {"ಅದಕ್ಕೆ", "ಹೇಳಿ", "ಜೊತೆ", "ಜೊತೆಗೆ", "ಆಮೇಲೆ", "ತುಂಬಾ", "ಎಲ್ಲಾ", "ಬೇಗ",
                    "ಆಗಲ್ಲ", "ಆಗುತ್ತೆ", "ಮತ್ತೆ", "ಏನ್", "ನನ್ನ", "ನಿನ್ನ", "ಖಂಡಿತ"}


def load_variants():
    out = []
    with (REF / "variants.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            v, c = (r.get("variant") or "").strip(), (r.get("canonical") or "").strip()
            if v and c and v != c:
                out.append((re.compile(SOW + re.escape(nfc(v)) + EOW), nfc(c)))
    out.sort(key=lambda x: -len(x[0].pattern))
    return out


def normalize_text(text: str, to: str) -> str:
    text = nfc(text).replace("‌", "").replace("‍", "")
    text = re.sub(r"[ \t]+", " ", text)
    for pat, rep in load_variants():
        text = pat.sub(rep, text)
    for pat, rep in NORM_RULES:
        text = pat.sub(rep, text)
    if to == "formal":
        # reverse lexicon (neutral + casual entries, whole words only)
        rev = []
        with (REF / "lexicon.tsv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("kind", "word") != "word" or r.get("level") == "mix":
                    continue
                if r["formal"] != r["spoken"]:
                    rev.append((nfc(r["spoken"]), nfc(r["formal"])))
        text = re.sub(SOW + "(ನಿಮಿ|ನಮಿ|ನಂ|ನಿಂ)ಗ್" + EOW, r"\1ಗೆ", text)
        seen = set(AMBIGUOUS_SPOKEN)
        rev.sort(key=lambda x: -len(x[0]))
        for spoken, formal in rev:
            if spoken in seen:
                continue  # first (longest/first-listed) mapping wins
            seen.add(spoken)
            text = re.sub(SOW + re.escape(spoken) + EOW, formal, text)
        for pat, rep in FORMAL_RULES:
            text = pat.sub(rep, text)
    elif to == "colloquial":
        text = convert_text(text, "casual")
    return text


# ---------------------------------------------------------------- romanize

VOWELS = {"ಅ": "a", "ಆ": "aa", "ಇ": "i", "ಈ": "ee", "ಉ": "u", "ಊ": "oo", "ಋ": "ru",
          "ಎ": "e", "ಏ": "e", "ಐ": "ai", "ಒ": "o", "ಓ": "o", "ಔ": "au"}
MATRAS = {"ಾ": "aa", "ಿ": "i", "ೀ": "ee", "ು": "u", "ೂ": "oo", "ೃ": "ru",
          "ೆ": "e", "ೇ": "e", "ೈ": "ai", "ೊ": "o", "ೋ": "o", "ೌ": "au"}
CONS = {"ಕ": "k", "ಖ": "kh", "ಗ": "g", "ಘ": "gh", "ಙ": "n", "ಚ": "ch", "ಛ": "ch", "ಜ": "j",
        "ಝ": "jh", "ಞ": "n", "ಟ": "t", "ಠ": "th", "ಡ": "d", "ಢ": "dh", "ಣ": "n", "ತ": "t",
        "ಥ": "th", "ದ": "d", "ಧ": "dh", "ನ": "n", "ಪ": "p", "ಫ": "ph", "ಬ": "b", "ಭ": "bh",
        "ಮ": "m", "ಯ": "y", "ರ": "r", "ಱ": "r", "ಲ": "l", "ವ": "v", "ಶ": "sh", "ಷ": "sh",
        "ಸ": "s", "ಹ": "h", "ಳ": "l", "ೞ": "l"}
LABIALS = set("ಪಫಬಭಮಯರಲವಶಷಸಹ")  # ಂ before these reads as m
CHAT_SHORTEN = {"aa": "a", "ee": "i", "oo": "u"}


def romanize(text: str, style: str = "plain") -> str:
    text = nfc(text)
    out = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch in CONS:
            out.append(CONS[ch])
            if nxt in MATRAS:
                v = MATRAS[nxt]
                out.append(CHAT_SHORTEN.get(v, v) if style == "chat" else v)
                i += 2
                continue
            if nxt == "್":
                i += 2
                continue
            out.append("a")
        elif ch in VOWELS:
            v = VOWELS[ch]
            out.append(CHAT_SHORTEN.get(v, v) if style == "chat" else v)
        elif ch == "ಂ":
            out.append("m" if (nxt in LABIALS or nxt == "" or not re.match(K, nxt)) else "n")
        elif ch == "ಃ":
            out.append("h")
        elif "೦" <= ch <= "೯":
            out.append(str(ord(ch) - 0x0CE6))
        elif ch in "‌‍":
            pass
        else:
            out.append(ch)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------- test

def run_tests() -> int:
    path = ROOT / "tests" / "cases.tsv"
    fails = total = 0
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            mode = (r.get("mode") or "convert").strip()
            src, exp = nfc(r["input"].strip()), nfc(r["expected"].strip())
            if mode == "convert":
                got = convert_text(src, (r.get("level") or "casual").strip())
            elif mode == "formal":
                got = normalize_text(src, "formal")
            elif mode == "normalize":
                got = normalize_text(src, "none")
            elif mode == "roman":
                got = romanize(src, (r.get("level") or "chat").strip())
            else:
                continue
            total += 1
            if got != exp:
                fails += 1
                print(f"FAIL [{mode}] {src}\n  expected: {exp}\n  got:      {got}")
    print(f"{total - fails}/{total} passed")
    return 1 if fails else 0


# ---------------------------------------------------------------- cli

def read_input(path: str | None) -> str:
    if path and path != "-":
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("lint", help="flag bookish forms")
    p.add_argument("file", nargs="?")
    p.add_argument("--level", choices=LEVELS, default="mix", help="highest swap level to suggest (default mix)")
    p.add_argument("--strict", action="store_true", help="exit 1 when anything is flagged")

    p = sub.add_parser("convert", help="written → spoken")
    p.add_argument("file", nargs="?")
    p.add_argument("--level", choices=LEVELS, default="casual",
                   help="neutral: grammar + safe words; casual: + ನನ್/ನಿಮ್/ಏನ್ etc; mix: + English code-mix")

    p = sub.add_parser("normalize", help="clean STT output")
    p.add_argument("file", nargs="?")
    p.add_argument("--to", choices=["none", "colloquial", "formal"], default="none",
                   help="none: unify spellings only; colloquial: also convert; formal: approximate formal")

    p = sub.add_parser("roman", help="Kannada → Latin")
    p.add_argument("file", nargs="?")
    p.add_argument("--style", choices=["plain", "chat"], default="chat")

    sub.add_parser("test", help="run regression cases")

    a = ap.parse_args(argv)
    if a.cmd == "test":
        return run_tests()
    text = read_input(a.file)
    if a.cmd == "convert":
        sys.stdout.write(convert_text(text, a.level))
    elif a.cmd == "normalize":
        sys.stdout.write(normalize_text(text, a.to))
    elif a.cmd == "roman":
        sys.stdout.write(romanize(text, a.style))
    elif a.cmd == "lint":
        findings = lint_text(text, a.level)
        words = max(1, len(re.findall(f"{K}+", text)))
        for ln, before, after in findings:
            print(f"line {ln}: {before}  →  {after}")
        print(f"\n{len(findings)} bookish span(s) in ~{words} Kannada words "
              f"({100 * len(findings) / words:.1f} per 100 words).")
        if a.strict and findings:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
