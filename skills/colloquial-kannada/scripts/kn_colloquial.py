#!/usr/bin/env python3
"""Colloquial (spoken) Kannada toolkit.

Subcommands
  lint       flag bookish forms and suggest spoken ones (exit 1 if any found with --strict)
  convert    rewrite written Kannada into spoken Bengaluru-register Kannada (rule-based)
  normalize  clean STT output: unify spelling variants, optionally map to approximate formal
  roman      transliterate Kannada script to Latin (plain or chat/Kanglish style)
  tts        prepare text for a TTS engine: approved respellings, engine fixes, hazard report
  pls        export approved respellings as a PLS pronunciation dictionary (ElevenLabs)
  suggest    list spoken forms the sound patterns predict but nobody has approved yet
  learn      record one native correction: lexicon row + test case, undone if any test breaks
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

import kn_sound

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
            # ನಮ್ಮ ಮೆಟ್ರೋ is a proper name, so it keeps the full form
            metro = "|ಮೆಟ್ರೋ" if formal == "ನಮ್ಮ" else ""
            # ನಿನ್ನ ಕರೀತಾ ಇದ್ದಾರೆ: "you" as the object of the verb, not "your"
            metro += "|ಕರೀ|ಕರೆಯು" if formal == "ನಿನ್ನ" else ""
            # ನಾನು ನಾನ್ ವೆಜ್ ತಿನ್ನಲ್ಲ, so the two ನಾನ್ do not run together
            metro += "|ಮಾಂಸಾಹಾರ|ನಾನ್" if formal == "ನಾನು" else ""
            pat = re.compile(SOW + re.escape(formal) + f"(?= (?!ಅಂತ{EOW}|ಅಂದ್ರೆ{EOW}{metro}){K})")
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


# "to" loses its last vowel before another word: ಮನೆಗೆ ಹೋಗ್ತೀನಿ → ಮನೆಗ್ ಹೋಗ್ತೀನಿ (native speaker, 2026-12-25).
# Left alone: words whose ಗೆ is not "to" (ಹೇಗೆ, ಹೀಗೆ, ಬಾಡಿಗೆ), and ಗೆ straight after a consonant (ಸ್ಕೂಲ್ಗೆ).
GE_NOUNS = ("ಹೇಗೆ|ಹೀಗೆ|ಏಗೆ|ಈಗೆ|ಜೊತೆಗೆ|ಒಟ್ಟಿಗೆ|ಅಡಿಗೆ|ಬಾಡಿಗೆ|ಸಾರಿಗೆ|ಹೊಲಿಗೆ|ಹಾಸಿಗೆ|ಬೇಸಿಗೆ|ಹೋಳಿಗೆ|ಓಳಿಗೆ|ಜೀರಿಗೆ|ಮಲ್ಲಿಗೆ|ಸಂಪಿಗೆ|"
            "ಪೀಳಿಗೆ|ದೀವಳಿಗೆ|ಮಳಿಗೆ|ಗುಳಿಗೆ|ಒಪ್ಪಿಗೆ|ನಡಿಗೆ|ಸಲಿಗೆ|ಏಳಿಗೆ|ದೇಣಿಗೆ|ಮುತ್ತಿಗೆ|ಘಳಿಗೆ|ಗಳಿಗೆ|ನಂಬಿಗೆ|ಹೊಗೆ|ಬಗೆ|ತೆಗೆ|"
            "ಮಜ್ಜಿಗೆ|ತೆರಿಗೆ|ಕಟ್ಟಿಗೆ|ಸೇವಂತಿಗೆ|ಶಾವಿಗೆ|ಮಾಳಿಗೆ|ಹೇಸಿಗೆ|ಮೈಲಿಗೆ|ಸಂಡಿಗೆ|ಗಡಿಗೆ|ಹೆಚ್ಚಿಗೆ|ಇತ್ತೀಚ[ಿೆ]ಗೆ|"
            "{K}*ವಣಿಗೆ|{K}*ವರೆಗೆ|{K}*ೊಂದಿಗೆ|{K}*ೊಟ್ಟಿಗೆ")
HALF_G = _r(f"{SOW}(?!(?:{GE_NOUNS.replace('{K}', K)}){EOW})({K}+[ಿೀೆೇೈೂೊೋ])ಗೆ(?= (?!ಅಂತ{EOW}|ಅಂದ್ರೆ{EOW}){K})", r"\1ಗ್")

# ಇದಾರೆ, ಮಾಡ್ತಿದೀನಿ → ಇದ್ದಾರೆ, ಮಾಡ್ತಿದ್ದೀನಿ, for text already written with a single ದ
DOUBLE_D = _r(f"([ಇಿ])ದ(?=(?:ೀನಿ|ೀವಿ|ೀಯಾ?|ೀರಿ|ೀರಾ|ಾನೆ|ಾಳೆ|ಾರೆ){EOW})", r"\1ದ್ದ")


def _lu_purpose(m: re.Match) -> str:
    word = m.group(0)
    if word in LU_EXCEPTIONS:
        return word
    return word[:-2] + "ಕ್"


PRE_RULES = [
    # ಊಟದ is "of the meal", not a verb form (native speaker, 2026-12-26)
    _r(f"{SOW}ಊಟದ (?:ನಂತರ|ಬಳಿಕ){EOW}", "ಊಟ ಆದ್ಮೇಲೆ"),
    # phrase fusions, applied before the lexicon (which maps a bare ನಂತರ → ಆಮೇಲೆ)
    _r(f"ದ (?:ನಂತರ|ಮೇಲೆ|ಬಳಿಕ){EOW}", "ದ್ಮೇಲೆ"),
    _r(f"ದನಂತರ{EOW}", "ದ್ಮೇಲೆ"),
    _r(f"({C})ುವ ಮೊದಲು{EOW}", r"\1ಕ್ ಮುಂಚೆ"),
    _r(f"({C})ುವುದಕ್ಕೆ ಮುಂಚೆ{EOW}", r"\1ಕ್ ಮುಂಚೆ"),
]

MORPH_RULES = [
    # --- ಮರೆಯಬೇಡ → ಮರೀಬೇಡ, ಹೊಡೆಯಬಾರದು → ಹೊಡೀಬಾರ್ದು, ಕುಡಿಯಬೇಕು → ಕುಡೀಬೇಕು
    _r(f"(?<={K})[ಿೆ]ಯ(?=ಬೇಕ|ಬೇಡ|ಬಾರ|ಬಹುದ)", "ೀ"),
    _r(f"ೀಬಾರದು{EOW}", "ೀಬಾರ್ದು"),
    _r(f"ೀಬಹುದು{EOW}", "ೀಬೋದು"),
    # --- -ಇಯು / -ಎಯು stems: ಕುಡಿಯುತ್ತೇನೆ → ಕುಡೀತೀನಿ
    _r(f"[ಿೆ]ಯುತ್ತ(?!ೆ{EOW}|ದೆ|ಾ *\\?)", "ೀತ"),
    # --- generic -ುತ್ತ- contraction (consonant must not be word-initial: protects ಸುತ್ತು)
    _r(f"(?<={K})({C})ುತ್ತ(?!ೆ{EOW}|ದೆ|ಾ *\\?)", r"\1್ತ"),
    # --- 3rd (kept uncontracted) neuter present: ಆಗುತ್ತದೆ → ಆಗುತ್ತೆ ; question ಆಗುತ್ತದೆಯೇ → ಆಗುತ್ತಾ
    _r(f"ುತ್ತದೆಯೇ{EOW}", "ುತ್ತಾ"),
    _r(f"ುತ್ತದೆಯಾ{EOW}", "ುತ್ತಾ"),
    _r(f"ುತ್ತದೆ{EOW}", "ುತ್ತೆ"),


    # --- present endings after contraction
    _r(f"(?<=[್ೀ])ತೇನೆ{EOW}", "ತೀನಿ"),
    _r(f"(?<=[್ೀ])ತೇವೆ{EOW}", "ತೀವಿ"),
    _r(f"(?<=[್ೀ])ತೀಯೆ{EOW}", "ತೀಯ"),

    # --- ಇದ್ದ- family (progressive, perfect, ಇರು). Every verb keeps ದ್ದ (native speaker, 2026-12-25)
    _r(f"ದ್ದೇನೆ{EOW}", "ದ್ದೀನಿ"),
    _r(f"ದ್ದೇವೆ{EOW}", "ದ್ದೀವಿ"),
    _r(f"ದ್ದೀಯೆ{EOW}", "ದ್ದೀಯ"),
    DOUBLE_D,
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
    _r(f"(?<={K})({C})ಲಿಲ್ಲವೇ{EOW}", r"\1್ಲಿಲ್ವಾ"),   # ನೋಡಲಿಲ್ಲವೇ? → ನೋಡ್ಲಿಲ್ವಾ?
    _r(f"ೋಣವೇ{EOW}", "ೋಣ್ವಾ"),                # ಸಿಗೋಣವೇ? → ಸಿಗೋಣ್ವಾ?, ಹೋಗೋಣವೇ? → ಹೋಗೋಣ್ವಾ?
    # yes/no questions: ತರಬೇಕೇ? → ತರ್ಬೇಕಾ?, ಮಾಡಬಹುದೇ? → ಮಾಡ್ಬೋದಾ? (ಬೇಕೇ ಬೇಕು is emphasis, not a question)
    _r(f"ಬೇಕೇ{EOW}(?! ಬೇಕ)", "ಬೇಕಾ"),
    _r(f"(?<={K})({C})ಬಹುದೇ{EOW}", r"\1್ಬೋದಾ"),
    _r(f"ೀಬಹುದೇ{EOW}", "ೀಬೋದಾ"),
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
    HALF_G,
    # three verbs confirmed so far: ತಗೊಂಡ್ ಬಾ, ಮಾಡ್ಕೊಂಡ್ ಬರ್ತೀನಿ, ಹಾಕ್ಕೊಂಡ್ ಬಾ
    _r(f"{SOW}(ತಗೊಂಡ|ಮಾಡ್ಕೊಂಡ|ಹಾಕ್ಕೊಂಡ)ು(?= {K})", r"\1್"),

    # --- clean-up: collapse doubled consonant before a contracted cluster, ನ್ತ → ಂತ
    _r(f"({C})್\\1್({C})", r"\1್\2"),
    _r("ನ್ತ", "ಂತ"),
]

# Casual-only rules (skipped at --level neutral). Native-checked, Bengaluru, Dec 2026 (ಮಾಡ್ ಗುರು, ಹೇಳ್ ಗುರು, ಬಾ ಮಗಾ).
VOCATIVES = "ಗುರು|ಮಗಾ|ಮಚ್ಚಾ|ಮಚ್ಚ|ಬ್ರೋ"
POLITE_IMPERATIVES = "ಮಾಡಿ|ಹೇಳಿ|ನೋಡಿ|ಕೊಡಿ|ಹೋಗಿ|ಕೇಳಿ|ಬಿಡಿ|ಓದಿ|ಹಾಕಿ|ಇಡಿ"
CASUAL_RULES = [
    # questions end in -ರಾ: ಹೇಗಿದ್ದೀರಿ? → ಹೇಗಿದ್ದೀರಾ?, ಎಷ್ಟಕ್ ಕೊಡ್ತೀರಿ? → ಕೊಡ್ತೀರಾ? (native speaker, 2026-12-26)
    _r(r"(್ತೀ|ೀತೀ|ದ್ದೀ)ರಿ(?= *\?)", r"\1ರಾ"),
    _r(r"(ದ್ದೀ)ಯ(?= *\?)", r"\1ಯಾ"),               # ಎಲ್ಲಿದ್ದೀಯ? → ಎಲ್ಲಿದ್ದೀಯಾ?
    # A friend vocative (ಗುರು, ಮಗಾ) takes the bare ನೀನು imperative, never the polite -ಇ form:
    # ಫಾಲೋ ಮಾಡಿ ಗುರು → ಫಾಲೋ ಮಾಡ್ ಗುರು, ಬನ್ನಿ ಮಗಾ → ಬಾ ಮಗಾ.
    _r(f"{SOW}({'|'.join(w[:-1] for w in POLITE_IMPERATIVES.split('|'))})ಿ (?=(?:{VOCATIVES}){EOW})", r"\1್ "),
    _r(f"{SOW}ಬನ್ನಿ (?=(?:{VOCATIVES}){EOW})", "ಬಾ "),
]

LU_RULE = re.compile(f"{SOW}{K}*{C}ಲು{EOW}")

# "can't do X": the purpose form and ಆಗಲ್ಲ fuse into one word for every verb:
# ಹೋಗೋಕ್ಕಾಗಲ್ಲ, ಮಾಡೋಕ್ಕಾಗಲ್ಲ, ಬರೋಕ್ಕಾಗಲ್ಲ (not ಹೋಗಕ್ ಆಗಲ್ಲ). Native-checked 2026-12-13.
# The purpose form alone stays ಮಾಡಕ್ (ಕೆಲಸ ಮಾಡಕ್ ಹೋದ).
ABILITY_RULE = _r(f"{SOW}({K}*{C})ಕ್ ಆಗಲ್ಲ{EOW}", r"\1ೋಕ್ಕಾಗಲ್ಲ")


def convert_text(text: str, level: str = "casual") -> str:
    text = nfc(text)
    for pat, rep in PRE_RULES:
        text = pat.sub(rep, text)
    text = apply_lexicon(text, load_lexicon(level))
    for pat, rep in MORPH_RULES:
        text = pat.sub(rep, text)
    text = LU_RULE.sub(_lu_purpose, text)
    text = ABILITY_RULE[0].sub(ABILITY_RULE[1], text)
    if LEVELS[level] >= LEVELS["casual"]:
        for pat, rep in CASUAL_RULES:
            text = pat.sub(rep, text)
        text = kn_sound.apply(text, approved_patterns())
    return text


def approved_patterns() -> list:
    return [pid for pid, r in kn_sound.load_patterns().items() if r["status"] == "approved"]


# ---------------------------------------------------------------- suggest / learn

def suggest_text(text: str, level: str = "casual") -> dict:
    """What the unapproved sound patterns would change: {pattern id: {before: after}}."""
    pending = [pid for pid, r in kn_sound.load_patterns().items() if r["status"] == "candidate"]
    log: list = []
    kn_sound.apply(convert_text(text, level), pending, log)
    out: dict = {}
    for pid, a, b in log:
        out.setdefault(pid, {})[a] = b
    return out


def learn(written: str, spoken: str, kind: str, level: str, note: str) -> int:
    """Add a correction and its test together. Any failure restores both files."""
    written, spoken = nfc(written.strip()), nfc(spoken.strip())
    for label, w in (("written", written), ("spoken", spoken)):
        if not re.fullmatch(f"{K}+(?: {K}+)*", w):
            print(f"the {label} form must be Kannada script: {w!r}")
            return 1
    if written == spoken or "\t" in note or "\n" in note:
        print("nothing to learn: the forms are the same, or the note has a tab or line break")
        return 1
    lex, cases = REF / "lexicon.tsv", ROOT / "tests" / "cases.tsv"
    old_lex, old_cases = lex.read_text(encoding="utf-8"), cases.read_text(encoding="utf-8")
    for line in old_lex.splitlines()[1:]:
        c = line.split("\t")
        if len(c) > 1 and nfc(c[0].strip()) == written:
            if nfc(c[1].strip()) == spoken:
                print("already in the lexicon")
                return 0
            print(f"conflict: the lexicon already says {c[0]} → {c[1]}. Edit that row by hand.")
            return 1
    test_level = level if LEVELS[level] >= LEVELS["casual"] else "casual"
    before = convert_text(written, test_level)
    pid = kn_sound.explain(written, spoken)
    src, exp = (f"{written} ದಿನ", f"{spoken} ದಿನ") if kind == "preword" else (written, spoken)

    def end(t):
        return t if t.endswith("\n") else t + "\n"
    lex.write_text(end(old_lex) + "\t".join([written, spoken, level, kind, note]) + "\n", encoding="utf-8")
    cases.write_text(end(old_cases) + "\t".join(["convert", test_level, src, exp]) + "\n", encoding="utf-8")
    if run_tests():
        lex.write_text(old_lex, encoding="utf-8")
        cases.write_text(old_cases, encoding="utf-8")
        print("not saved: a test failed, so both files are back as they were")
        return 1
    print(f"saved {written} → {spoken} (it used to come out as {before})")
    if pid:
        print(f"sound pattern {pid!r} ({kn_sound.load_patterns()[pid]['status']}) predicts this form")
    else:
        print("no sound pattern predicts this form. If more like it turn up, that is a new pattern.")
    return 0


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
    DOUBLE_D,
    _r(f"್ತಿರಾ{EOW}", "್ತೀರಾ"),
    _r(f"್ತಿಯಾ{EOW}", "್ತೀಯಾ"),
    _r(f"್ತಿಯ{EOW}", "್ತೀಯ"),
]

# approximate spoken → formal, for search/analytics. Lossy by design.
FORMAL_RULES = [
    _r(f"ೋಕ್ಕಾಗಲ್ಲ{EOW}", "ಲು ಆಗುವುದಿಲ್ಲ"),
    _r(f"ಂತೀನಿ{EOW}", "ನ್ನುತ್ತೇನೆ"),
    _r(f"ೀತೀನಿ{EOW}", "ಿಯುತ್ತೇನೆ"),
    _r(f"್ತಿ(?:ದ್)?ದೀನಿ{EOW}", "ುತ್ತಿದ್ದೇನೆ"),
    _r(f"್ತಿ(?:ದ್)?ದೀವಿ{EOW}", "ುತ್ತಿದ್ದೇವೆ"),
    _r(f"್ತಿ(?:ದ್)?ದೀಯ{EOW}", "ುತ್ತಿದ್ದೀಯ"),
    _r(f"್ತಿ(?:ದ್)?ದೀರಿ{EOW}", "ುತ್ತಿದ್ದೀರಿ"),
    _r(f"್ತಿ(?:ದ್)?ದೀರಾ{EOW}", "ುತ್ತಿದ್ದೀರಾ"),
    _r(f"್ತಿ(?:ದ್)?ದಾನೆ{EOW}", "ುತ್ತಿದ್ದಾನೆ"),
    _r(f"್ತಿ(?:ದ್)?ದಾಳೆ{EOW}", "ುತ್ತಿದ್ದಾಳೆ"),
    _r(f"್ತಿ(?:ದ್)?ದಾರೆ{EOW}", "ುತ್ತಿದ್ದಾರೆ"),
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
    _r(f"ಿ(?:ದ್)?ದೀನಿ{EOW}", "ಿದ್ದೇನೆ"),
    _r(f"ಿ(?:ದ್)?ದಾರೆ{EOW}", "ಿದ್ದಾರೆ"),
    _r(f"ಿ(?:ದ್)?ದಾನೆ{EOW}", "ಿದ್ದಾನೆ"),
    _r(f"{SOW}ಇ(?:ದ್)?ದೀನಿ{EOW}", "ಇದ್ದೇನೆ"),
    _r(f"{SOW}ಇ(?:ದ್)?ದೀರಾ{EOW}", "ಇದ್ದೀರಾ"),
    _r(f"{SOW}ಇ(?:ದ್)?ದಾರೆ{EOW}", "ಇದ್ದಾರೆ"),
    _r(f"ೋದು{EOW}", "ುವುದು"),
    _r(f"ದ್ಮೇಲೆ{EOW}", "ದ ನಂತರ"),
    _r(f"(?<={K})ದ್ರ([ುೊ]){EOW}", r"ದರ\1"),
    _r(f"(?<={K})({C})ಲ್ಲ{EOW}", r"\1ುವುದಿಲ್ಲ"),  # ಬರಲ್ಲ → ಬರುವುದಿಲ್ಲ
    _r(f"ಯ್ತು{EOW}", "ಯಿತು"),
    _r(f"ಯ್ತಾ{EOW}", "ಯಿತೇ"),
    # ಮರೀಬೇಡ → ಮರೆಯಬೇಡ, ಕುಡೀಬೇಕು → ಕುಡಿಯಬೇಕು
    _r(f"{SOW}(ಮರ|ಕರ|ಹೊಡ|ಬರ|ತೊಳ|ನಡ|ಪಡ|ಸೆಳ)ೀ(?=ಬೇಕ|ಬೇಡ|ಬಾರ್|ಬೋದು)", r"\1ೆಯ"),
    _r(f"(?<={K})ೀ(?=ಬೇಕ|ಬೇಡ|ಬಾರ್ದು|ಬೋದು)", "ಿಯ"),
    _r(f"ಯಬಾರ್ದು{EOW}", "ಯಬಾರದು"),
    _r(f"ಯಬೋದು{EOW}", "ಯಬಹುದು"),
    _r("್ಬೇಕ", "ಬೇಕ"),
    _r("್ಬೇಡ", "ಬೇಡ"),
    _r(f"್ಬೋದು{EOW}", "ಬಹುದು"),
    _r(f"(?<={K})್ಲಿಲ್ಲ{EOW}", "ಲಿಲ್ಲ"),
    _r("್ಕೊ", "ಿಕೊ"),
]


# spoken words that are ordinary words too; never reverse-map them
AMBIGUOUS_SPOKEN = {"ಅದಕ್ಕೆ", "ಹೇಳಿ", "ಜೊತೆ", "ಜೊತೆಗೆ", "ಆಮೇಲೆ", "ತುಂಬಾ", "ಎಲ್ಲಾ", "ಬೇಗ",
                    "ಆಗಲ್ಲ", "ಆಗುತ್ತೆ", "ಮತ್ತೆ", "ಏನ್", "ನನ್ನ", "ನಿನ್ನ", "ಖಂಡಿತ", "ನಿನ್ನೆ", "ದಿನದಲ್ಲಿ", "ದಿನ ಆಯ್ತು",
                    "ವರ್ಷದಿಂದ"}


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
    text = ABILITY_RULE[0].sub(ABILITY_RULE[1], text)
    if to == "formal":
        # reverse lexicon (neutral + casual entries, whole words only)
        rev = []
        with (REF / "lexicon.tsv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("kind", "word") not in ("word", "preword") or r.get("level") == "mix":
                    continue
                if r["spoken"] == "ಅವ್ರ್":
                    continue  # "his/their" or "they": cannot tell
                if r["formal"].endswith("ನ್ನು") and not re.search("(ನ್ನ|[ಾೇ]ನ)$", r["spoken"]):
                    continue  # ಬಿಲ್ is not always the object: never add -ಅನ್ನು back
                if r["formal"] != r["spoken"]:
                    rev.append((nfc(r["spoken"]), nfc(r["formal"])))
        text = re.sub(SOW + "(ನಿಮಿ|ನಮಿ|ನಂ|ನಿಂ)ಗ್" + EOW, r"\1ಗೆ", text)
        text = re.sub(SOW + f"({K}{{2,}}[ಿೊ])ಗ್" + EOW, r"\1ಗೆ", text)
        text = re.sub(SOW + "(ತಗೊಂಡ|ಮಾಡ್ಕೊಂಡ|ಹಾಕ್ಕೊಂಡ)್" + EOW, r"\1ು", text)
        text = re.sub(SOW + "ನಾನ್(?= ?-?(?:ವೆಜ್|ಸ್ಟಾಪ್|ಸ್ಟಿಕ್|ಎಸಿ))", "ನಾನ\u200c್", text)  # English "non-"
        # ಅವ್ನ್ is "he", but "his" before a postposition: ಅವ್ನ್ ಮೇಲೆ → ಅವನ ಮೇಲೆ
        text = re.sub(SOW + f"ಅವ್ನ್(?= (?:ಮೇಲೆ|ಹತ್ರ|ಜೊತೆ|ಬಗ್ಗೆ){EOW})", "ಅವನ", text)
        seen = set(AMBIGUOUS_SPOKEN)
        rev.sort(key=lambda x: -len(x[0]))
        for spoken, formal in rev:
            if spoken in seen:
                continue  # first (longest/first-listed) mapping wins
            seen.add(spoken)
            text = re.sub(SOW + re.escape(spoken) + EOW, formal, text)
        for pat, rep in FORMAL_RULES:
            text = pat.sub(rep, text)
        text = text.replace("ನಾನ\u200c್", "ನಾನ್")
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


# ---------------------------------------------------------------- tts (pronunciation layer)
# The engine reads letters faithfully; most "pronunciation" errors are text that does not match
# speech. This layer applies approved respellings (references/pronounce.tsv), applies engine fixes
# from references/hazards.tsv, and reports what still needs an ear. See references/pronunciation.md.

LATIN_KANNADA = re.compile(r"(?i)\b[a-z]*(?:aa|dh|bh|kh|gh|zh|ksh)[a-z]*\b|\b[a-z]*(?:ee|oo)[a-z]*[aiu]\b")
AUDIO_TAG = re.compile(r"\[[A-Za-z][A-Za-z ]*\]|/[^/\s][^/]*/")
ENGINE_STATES = {"ok", "fix", "candidate", "fails", "untested", "error"}


def load_hazards(engine: str):
    rows = []
    with (REF / "hazards.tsv").open(encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if engine not in (reader.fieldnames or []):
            known = [c for c in reader.fieldnames if c not in ("id", "find", "fix_to", "scope", "note")]
            raise SystemExit(f"no column for engine {engine!r} in hazards.tsv (have: {', '.join(known)})")
        for r in reader:
            state = (r.get(engine) or "untested").strip()
            if state not in ENGINE_STATES:
                raise SystemExit(f"hazards.tsv: {r['id']}: unknown state {state!r}")
            find = (r.get("find") or "").strip()
            rows.append({"id": r["id"], "find": re.compile(find) if find else None,
                         "fix_to": (r.get("fix_to") or "").strip(), "scope": r.get("scope", "").strip(),
                         "state": state, "note": (r.get("note") or "").strip()})
    return rows


def load_pronounce(include_candidates: bool = False):
    out = []
    with (REF / "pronounce.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            w, say, st = nfc((r.get("written") or "").strip()), nfc((r.get("say") or "").strip()), (r.get("status") or "").strip()
            if not w or not say or w == say:
                continue
            if st != "approved" and not (include_candidates and st == "candidate"):
                continue
            if re.search(K, w):
                pat = re.compile(SOW + re.escape(w) + EOW)
            else:
                pat = re.compile(r"(?i)(?<![A-Za-z])" + r"\s+".join(map(re.escape, w.split())) + r"(?![A-Za-z])")
            out.append((pat, say, (r.get("ipa") or "").strip(), w))
    out.sort(key=lambda x: -len(x[3]))
    return out


def tts_prep(text: str, engine: str = "eleven_v4", candidates: bool = False, ipa: bool = False):
    """Return (text for the engine, notes). notes: (line, level, hazard id, match, message)."""
    text = normalize_text(text, "none")
    for pat, say, ipa_form, _ in load_pronounce(candidates):
        text = pat.sub(f"/{ipa_form}/" if (ipa and ipa_form) else say, text)
    hazards = load_hazards(engine)
    for h in hazards:
        if h["find"] and h["fix_to"] and (h["state"] == "fix" or (candidates and h["state"] == "candidate")):
            text = h["find"].sub(h["fix_to"], text)
    notes = []
    for ln, line in enumerate(text.splitlines(), 1):
        # eleven_v3/v4 audio tags ([pause], [laughs softly]) and inline IPA (/raːma/) are not text to check
        line = AUDIO_TAG.sub(lambda m: " " * len(m.group(0)), line)
        for h in hazards:
            if not h["find"]:
                continue
            for m in h["find"].finditer(line):
                a, b = m.start(), m.end()
                while a > 0 and not line[a - 1].isspace():
                    a -= 1
                while b < len(line) and not line[b].isspace():
                    b += 1
                word = line[a:b].strip(".,?!;:")
                if h["state"] == "error":
                    notes.append((ln, "ERROR", h["id"], word, h["note"]))
                elif h["state"] == "candidate":
                    fix = h["find"].sub(h["fix_to"], word)
                    notes.append((ln, "fix?", h["id"], word, f"candidate fix {word} → {fix} (apply with --candidates). {h['note']}"))
                elif h["state"] in ("fails",) or (h["state"] == "untested" and h["scope"] == "rare"):
                    notes.append((ln, "listen", h["id"], word, h["note"]))
        for m in LATIN_KANNADA.finditer(line):
            notes.append((ln, "check", "latin-kannada", m.group(0),
                          "looks like a Kannada word in Latin letters; the engine will give it English vowels. "
                          "Write it in Kannada script, as said, and add it to pronounce.tsv."))
    # one note per (line, hazard, word)
    seen, uniq = set(), []
    for n in notes:
        if n[:4] not in seen:
            seen.add(n[:4]); uniq.append(n)
    return text, uniq


def export_pls(lang: str = "kn") -> str:
    from xml.sax.saxutils import escape
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<lexicon version="1.0" xmlns="http://www.w3.org/2005/01/pronunciation-lexicon" alphabet="ipa" xml:lang="{lang}">']
    for _, say, ipa_form, written in sorted(load_pronounce(), key=lambda x: x[3]):
        body = f"<phoneme>{escape(ipa_form)}</phoneme>" if ipa_form else f"<alias>{escape(say)}</alias>"
        out.append(f"  <lexeme><grapheme>{escape(written)}</grapheme>{body}</lexeme>")
    out.append("</lexicon>")
    return "\n".join(out) + "\n"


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
            elif mode == "sound":  # every pattern on, approved or not
                got = kn_sound.apply(src, kn_sound.load_patterns())
            elif mode == "tts":
                opts = (r.get("level") or "eleven_v4").strip().split("+")
                got = tts_prep(src, opts[0], candidates="candidates" in opts)[0]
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

    p = sub.add_parser("tts", help="prepare text for a TTS engine and report pronunciation hazards")
    p.add_argument("file", nargs="?")
    p.add_argument("--engine", default="eleven_v4", help="hazards.tsv column to use (default eleven_v4)")
    p.add_argument("--candidates", action="store_true", help="also apply fixes not yet approved by ear")
    p.add_argument("--ipa", action="store_true", help="send IPA for pronounce.tsv rows that have it (eleven_v3/v4 only)")
    p.add_argument("--strict", action="store_true", help="exit 1 on errors (digits, symbols, abbreviations)")

    p = sub.add_parser("pls", help="export approved pronounce.tsv rows as a PLS lexicon (ElevenLabs pronunciation dictionary)")
    p.add_argument("--lang", default="kn")

    p = sub.add_parser("suggest", help="list spoken forms predicted by sound patterns still waiting for approval")
    p.add_argument("file", nargs="?")

    p = sub.add_parser("learn", help="record a native correction with its test case")
    p.add_argument("written")
    p.add_argument("spoken")
    p.add_argument("--kind", choices=["word", "prefix", "phrase", "preword"], default="word")
    p.add_argument("--level", choices=LEVELS, default="neutral")
    p.add_argument("--note", default="native correction")

    sub.add_parser("test", help="run regression cases")

    a = ap.parse_args(argv)
    if a.cmd == "test":
        return run_tests()
    if a.cmd == "pls":
        sys.stdout.write(export_pls(a.lang))
        return 0
    if a.cmd == "learn":
        return learn(a.written, a.spoken, a.kind, a.level, a.note)
    text = read_input(a.file)
    if a.cmd == "suggest":
        pats, found = kn_sound.load_patterns(), suggest_text(text)
        for pid, pairs in found.items():
            print(f"[{pid}] {pats[pid]['what']}")
            print("  " + ", ".join(f"{x} → {y}" for x, y in pairs.items()))
        if not found:
            print("no unapproved sound changes predicted")
        return 0
    if a.cmd == "convert":
        sys.stdout.write(convert_text(text, a.level))
    elif a.cmd == "normalize":
        sys.stdout.write(normalize_text(text, a.to))
    elif a.cmd == "roman":
        sys.stdout.write(romanize(text, a.style))
    elif a.cmd == "tts":
        out, notes = tts_prep(text, a.engine, a.candidates, a.ipa)
        sys.stdout.write(out)
        for ln, level, hid, word, msg in notes:
            print(f"line {ln}: [{level}] {hid}: {word}  {msg}", file=sys.stderr)
        if a.strict and any(n[1] == "ERROR" for n in notes):
            return 1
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
