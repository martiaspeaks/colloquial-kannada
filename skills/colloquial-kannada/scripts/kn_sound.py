"""General sound rules of spoken Kannada, as opposed to the word-by-word lexicon.

Written Kannada keeps short vowels that speech drops. After the first syllable, a short ಅ/ಇ/ಉ between
two single consonants goes, a double consonant left next to another consonant becomes single
(ಸುಮ್ಮನೆ → ಸುಮ್ನೆ), and a word-final ಉ/ಎ goes before another word but stays at a pause (ಕೆಳಗ್ ತಳ್ಳು).
That tendency is too broad to apply blindly (ಗೋಪುರ, ತರಕಾರಿ and ಅಳತೆ keep the vowel), so it is split
into narrow patterns in references/sound_patterns.tsv. Only `approved` patterns change text;
`candidate` ones are only suggested. See references/sound-rules.md.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"
KCH = "ಀ-೿‌‍"
WORD = re.compile(f"[{KCH}]+")
_UNIT = re.compile("((?:[ಕ-ಹೞ]್)*[ಕ-ಹೞ]|[ಅ-ಔ])([ಾ-ೌ]?)(್?)([ಂಃ]?)")
_VOWEL_LETTER = re.compile("^[ಅ-ಔ]")
SHORT = {"", "ಿ", "ು"}

# English words written in Kannada script stay whole (native rule, 2026-12-13): no clipping before their endings.
ENGLISH = re.compile("^(?:ಮೀಟರ|ನಂಬರ|ಡ್ರೈವರ|ಆರ್ಡರ|ಪೇಪರ|ಸೂಪರ|ಕಂಪ್ಯೂಟರ|ಓನರ|ಲೀಡರ|ಟೀಚರ|ಆಫೀಸರ|ಮ್ಯಾನೇಜರ|ಕಸ್ಟಮರ|ಲೆಟರ|"
                     "ಸೆಂಟರ|ಪವರ|ವಾಟರ|ಟವರ|ಸ್ಕೂಟರ|ಮೋಟರ|ಪ್ಲೇಯರ|ಕಲರ|ಡಾಲರ|ಪ್ರಿನ್ಸಿಪಾಲ|ಇಂಜಿನಿಯರ|ಎಂಜಿನಿಯರ|ಡಾಕ್ಟರ|ಲಾಯರ|ನರ್ಸ|ಫಿಲ್ಟರ|ಮಾಸ್ಟರ|ಬ್ಯಾನರ|ಪೋಸ್ಟರ|ಸ್ಟಿಕರ|ಸಿಗ್ನಲ|ಹೋಟೆಲ|ಚಾನಲ|ಚಾನೆಲ|ಮಾಡಲ|ಲೆವೆಲ|ಟ್ಯಾಕ್ಸ|ಬಸ|ರೋಡ|ಟಿಕೆಟ|ಕಂಪನಿ|ಕಂಪೆನಿ|ಸಿಟಿ|ಪಾರ್ಟಿ|ಲಾರಿ|"
                     "ಯೂನಿವರ್ಸಿಟಿ|ಟಿವಿ|ಬೇಕರಿ|ಡೈರಿ|ಲೈಬ್ರರಿ|ಡೆಲಿವರಿ|ಸೆಕ್ಯೂರಿಟಿ|ಸೆಕ್ಯುರಿಟಿ|ಕಮಿಟಿ|ಸೊಸೈಟಿ|ಕಾಪಿ|ಡ್ಯೂಟಿ|ಎಮರ್ಜೆನ್ಸಿ|ಏಜೆನ್ಸಿ)|ಫ|್ಯಾ")
PLACE_END = ("ಹಳ್ಳಿ", "ನಗರ", "ಪೇಟೆ", "ಪುರ", "ಕೋಟೆ", "ಘಟ್ಟ", "ಬಾವಿ", "ವಾಡಿ", "ಗುಡಿ", "ಪಾಳ್ಯ", "ಕೆರೆ", "ಸಂದ್ರ")
WHERE = ("ಕೆಳಗೆ", "ಒಳಗೆ", "ಹೊರಗೆ")
NUMBERS = ("ಒಂದು", "ಎರಡು", "ಮೂರು", "ನಾಲ್ಕು", "ಐದು", "ಆರು", "ಏಳು", "ಎಂಟು", "ಹತ್ತು", "ನೂರು", "ಇನ್ನೂರು", "ಮುನ್ನೂರು",
           "ನಾನೂರು", "ಐನೂರು", "ಆರ್ನೂರು", "ಏಳ್ನೂರು", "ಎಂಟ್ನೂರು", "ಒಂಬೈನೂರು")


def units(word: str):
    """Split into [consonants, vowel sign, virama, anusvara]; None when the word is not plain Kannada."""
    out, p = [], 0
    for m in _UNIT.finditer(word):
        if m.start() != p:
            return None
        out.append(list(m.groups()))
        p = m.end()
    return out if out and p == len(word) else None


def _join(us) -> str:
    return "".join("".join(u) for u in us)


def _is_double(u) -> bool:
    return len(u[0]) == 3 and u[0][0] == u[0][2]


def _droppable(us, i: int) -> bool:
    """Short vowel after the first syllable, one consonant (or a double one) before it, one after it."""
    if not 1 <= i < len(us) - 1:
        return False
    c, v, vir, an = us[i]
    n = us[i + 1]
    before = us[i - 1]
    return (v in SHORT and not vir and not an and not _VOWEL_LETTER.match(c) and (len(c) == 1 or _is_double(us[i]))
            and len(n[0]) == 1 and not n[2] and not _VOWEL_LETTER.match(n[0]) and not before[2])


def _drop(us, i: int):
    us = [u[:] for u in us]
    us[i] = [us[i][0][-1], "", "್", ""]
    return us


def _ending(word: str, cons: str, vowels: str, short=SHORT, allow_double=True) -> str:
    us = units(word)
    if not us or ENGLISH.search(word):
        return word
    # the consonant that starts the last syllable, or the one before a dative -ಗೆ / -ಗೂ (ಅವರಿಗೆ)
    j = len(us) - 1
    if us[j][0] == "ಗ" and us[j][1] in ("ೆ", "ೂ", "ೇ") and us[j - 1][1] == "ಿ":
        j, vowels = j - 1, "ಿ"
    i = j - 1
    if (_droppable(us, i) and us[j][0] in cons and us[j][1] and us[j][1] in vowels
            and us[i][0] != "ಯ" and us[i][1] in short and (allow_double or not _is_double(us[i]))):
        return _join(_drop(us, i))
    return word


_approved = None


def approved_places() -> dict:
    """Names the native speaker has already ruled on win over the pattern (ಯಶವಂತಪುರ → ಯಶ್ವಂತ್ಪುರ)."""
    global _approved
    if _approved is None:
        with (REF / "pronounce.tsv").open(encoding="utf-8") as f:
            _approved = {r["written"]: r["say"] for r in csv.DictReader(f, delimiter="\t")
                         if r["status"] == "approved" and WORD.fullmatch(r["written"])}
    return _approved


def _place(word: str) -> str:
    if word in approved_places():
        return approved_places()[word]
    end = next((e for e in PLACE_END if word.endswith(e) and len(word) > len(e) + 1), None)
    if not end:
        return word
    tail = "ನಗರ್" if end == "ನಗರ" else end
    us = units(word[:-len(end)])
    if not us or len(us) < 2:
        return word[:-len(end)] + tail
    if end == "ಹಳ್ಳಿ" and us[-1][0] in "ನರ" and not us[-1][1] and not us[-1][2]:
        # ದೇವನಹಳ್ಳಿ → ದೇವ್ನಳ್ಳಿ, ಬೊಮ್ಮನಹಳ್ಳಿ → ಬೊಮ್ನಳ್ಳಿ, ಉತ್ತರಹಳ್ಳಿ → ಉತ್ತರಳ್ಳಿ
        i = len(us) - 2
        if us[-1][0] == "ನ" and _droppable(us, i) and us[i][0][-1] != "ಯ":
            us = _drop(us, i)
        return _join(us) + "ಳ್ಳಿ"
    c, v, vir, an = us[-1]
    if v in ("", "ು") and not vir and not an and c[-1] != "ಯ" and (len(c) == 1 or _is_double(us[-1])):
        us[-1] = [c[-1], "", "್", ""]
    return _join(us) + tail


_AFTER_WORD = f"(?<![{KCH}])(%s)(?= ([{KCH}]))"


# Plural -ಗಳು, but not ತಿಂಗಳು "month" or ಮಗಳು "daughter", where ಗಳ belongs to the word.
PLURAL = re.compile("(?<!ಿಂ)(?<!^ಮ)ಗಳ(?:ು|ೂ|ೇ|ಿಗೆ|ಿಗೂ)$")
VE_NOUNS = ("ಮದುವೆ", "ಸೇತುವೆ", "ಸಾಸಿವೆ", "ಬಾಳುವೆ")  # verbs keep the vowel: ಬರುತ್ತವೆ, ಇವೆ, ಆಗುವೆ
KEEP_DU = re.compile("(?:ಬಹುದು|ಬಾರದು|ಇರದು|ಅಂತದು|(?<!ಯಾ)ವುದು)$")


def _du(word: str) -> str:
    return word if KEEP_DU.search(word) else _ending(word, "ದ", "ುೂೇ", short={"", "ು"}, allow_double=False)


def _ve(word: str) -> str:
    return _ending(word, "ವ", "ೆ") if word.endswith(VE_NOUNS) else word


def _lu_nu(word: str) -> str:
    # -ನೆ only after a double consonant (ಸುಮ್ಮನೆ, ತಣ್ಣನೆ): ರಚನೆ keeps its vowel, and in ಅರಮನೆ, ನಮ್ಮನೆ the end is ಮನೆ "house"
    if word.endswith("ನೆ"):
        us = units(word)
        if word in ("ನಮ್ಮನೆ", "ನಿಮ್ಮನೆ") or not us or len(us) < 3 or not _is_double(us[-2]):
            return word
        return _ending(word, "ನ", "ೆ", short={""})
    if word.endswith(("ನು", "ನೂ", "ನೇ")) and word[-3:-2] != "ವ" and word != "ಮೊದಲನೇ":
        return word  # ಅವನು → ಅವ್ನು, but not ಆತ್ನು, ತುಂಬ್ನೇ or ಎಲ್ನೂ: there -ನೇ/-ನೂ is added for emphasis
    if PLURAL.search(word) or word == "ತಮಿಳು":
        return word  # speakers keep the vowel of the plural: ಗಿಡಗಳು, not ಗಿಡಗ್ಳು
    return _ending(word, "ಲಳನ", "ುೂೇ", short={"", "ಿ", "ು"})


def _iyalli(word: str) -> str:
    if ENGLISH.search(word) or word.endswith("ರೀತಿಯಲ್ಲಿ"):
        return word
    return re.sub("ಿಯಲ್ಲಿ$", "ೀಲಿ", word)


RULES = {
    "ru": lambda w: _ending(w, "ರ", "ುೂೇೊ", short={"", "ಿ"}),
    "lu-nu": _lu_nu,
    "du": _du,
    "ve": _ve,
    "place": _place,
    "iyalli": _iyalli,
}


def load_patterns() -> dict:
    with (REF / "sound_patterns.tsv").open(encoding="utf-8") as f:
        rows = {r["id"]: r for r in csv.DictReader(f, delimiter="\t")}
    unknown = set(rows) - set(RULES) - {"where-g", "number"}
    if unknown:
        raise SystemExit(f"sound_patterns.tsv: no rule in code for {', '.join(sorted(unknown))}")
    return rows




def apply(text: str, ids, log: list | None = None) -> str:
    """Apply the named patterns. log collects (pattern id, before, after)."""
    ids = set(ids)

    def before_word(words, pid, skip_vowel):
        nonlocal text

        def rep(m):
            if skip_vowel and _VOWEL_LETTER.match(m.group(2)):
                return m.group(1)
            out = re.sub("(.)್\\1್$", r"\1್", m.group(1)[:-1] + "್")  # ಹತ್ತು → ಹತ್
            if log is not None:
                log.append((pid, m.group(1) + " …", out + " …"))
            return out
        text = re.sub(_AFTER_WORD % "|".join(words), rep, text)

    if "where-g" in ids:
        before_word(WHERE, "where-g", False)
    if "number" in ids:
        before_word(NUMBERS, "number", True)

    def word(m):
        w = m.group(0)
        for pid, fn in RULES.items():
            if pid in ids:
                out = fn(w)
                if out != w:
                    if log is not None:
                        log.append((pid, w, out))
                    return out
        return w
    return WORD.sub(word, text)


def explain(written: str, spoken: str):
    """Which pattern, if any, already predicts this correction."""
    for pid in load_patterns():
        for probe, want in ((written, spoken), (written + " ಕಾಲ್", spoken + " ಕಾಲ್")):
            if apply(probe, [pid]) == want:
                return pid
    return None
