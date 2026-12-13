#!/usr/bin/env python3
"""Measure a pronunciation-probe take with Praat (parselmouth).

    uv run --with praat-parselmouth --with numpy python tools/probe_measure.py probe.wav words.tsv

words.tsv: word<TAB>start<TAB>end, from the TTS word timestamps (ElevenLabs aligner times can run
0.1-0.2 s late, so windows are padded). Prints:
  segs  a coarse segment string per probe line: a/i/u vowel classes, N nasal or low-F1 voicing,
        s voiceless noise, _ silence, each with its length in ms. Read final vowels and held
        consonants off it (ರಾಮ ending "... N60 a220 _" keeps its final a).
  ru    first-vowel F2 for the ಋ words: ~1700+ Hz is "ri", ~1200 Hz is "ru".
  f3    10th-percentile F3 per word for retroflex/dental pairs: the retroflex should be lower.
The meter confirms contrasts; it cannot judge accent. A native speaker's ear decides.
"""
import sys
import numpy as np
import parselmouth

snd = parselmouth.Sound(sys.argv[1])
pitch = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=300)
form = snd.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
inten = snd.to_intensity(minimum_pitch=70, time_step=0.01)

W = []
for line in open(sys.argv[2], encoding="utf-8"):
    w, s, e = line.rstrip("\n").split("\t")
    W.append((w, float(s), float(e)))


def voiced(t):
    f0 = pitch.get_value_at_time(t)
    return bool(f0) and not np.isnan(f0)


def cls(t):
    i = inten.get_value(t)
    if i is None or np.isnan(i) or i < 40:
        return "_"
    if not voiced(t):
        return "s" if i > 50 else "_"
    f1, f2 = form.get_value_at_time(1, t), form.get_value_at_time(2, t)
    return "N" if f1 < 360 else "i" if f2 > 1750 else "u" if f2 < 1150 else "a"


def segs(a, b):
    runs, prev, n = [], None, 0
    for c in [cls(t) for t in np.arange(a, b, 0.01)] + [None]:
        if c == prev:
            n += 1
        else:
            if prev is not None:
                runs.append(f"{prev}{n * 10}")
            prev, n = c, 1
    return " ".join(runs)


def window(word):
    i = [k for k, x in enumerate(W) if x[0].strip(".,") == word.strip(".,")][0]
    s, e = W[i][1], W[i][2]
    nxt = W[i + 1][1] if i + 1 < len(W) else e + 0.3
    return max(0, s - 0.05), min(e + 0.1, nxt)


def f2_first(word):
    a, b = window(word)
    v = [t for t in np.arange(a, b, 0.01) if voiced(t)]
    v = v[: max(4, len(v) // 3)]
    return np.nanmedian([form.get_value_at_time(2, t) for t in v])


def f3_p10(word):
    a, b = window(word)
    I = {t: inten.get_value(t) or 0 for t in np.arange(a, b, 0.01)}
    peak = max(I.values())
    v = [t for t in I if voiced(t) and I[t] > peak - 15][2:-2]
    f3 = np.array([form.get_value_at_time(3, t) for t in v])
    return np.percentile(f3[~np.isnan(f3)], 10)


# probe lines are split on the [pause] tags
lines, cur = [], []
for w in W:
    if w[0].startswith("[pause"):
        lines.append(cur); cur = []
    elif w[0] != "...":
        cur.append(w)
lines.append(cur)
print("== segs")
for n, ws in enumerate(lines, 1):
    if ws:
        print(f"P{n:02d} " + segs(max(0, ws[0][1] - 0.1), ws[-1][2] + 0.25))
print("== ru")
for w in ["ಕೃಷ್ಣ", "ಕ್ರುಷ್ಣ", "ಮೃಗ", "ಮ್ರುಗ"]:
    try:
        print(f"{w:10s} F2={f2_first(w):5.0f}")
    except IndexError:
        pass
print("== f3")
for a, b in [("ಹಳ್ಳಿ", "ಹಲ್ಲಿ"), ("ಬಾಳೆ", "ಬಾಲೆ"), ("ಆಟ", "ಆತ"), ("ಕಾಡು", "ಕಾದು")]:
    try:
        fa, fb = f3_p10(a), f3_p10(b)
        print(f"{a:6s} {fa:5.0f}  {b:6s} {fb:5.0f}  retroflex lower by {fb - fa:+5.0f} Hz")
    except IndexError:
        pass
