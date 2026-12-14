# Pronunciation: making the TTS engine say it right

Read this before voicing any Kannada line, and whenever someone says a word "came out wrong".

## What actually goes wrong

A probe on ElevenLabs eleven_v4 (voice Benne, 13 Dec 2026), measured with Praat, found that the engine reads Kannada letters faithfully. Final vowels are kept (ರಾಮ is "Raama", not the Hindi "Raam"). ಳ, ಣ, ಟ and ಡ are properly retroflex. Double consonants are held. So almost every pronunciation complaint is one of two things:

1. **The text does not match speech.** This is most of them. The engine says exactly what is written, so a bookish or mis-scripted spelling comes out bookish or foreign:
   - Kannada words in Latin letters get English vowels: "Kanteerava" came out Khan-/Can-teerava, "Follow maadi" stayed bookish.
   - Names spelt as signposted, not as said: ವಿಧಾನ ಸೌಧ instead of ವಿಧಾನ್ ಸೌಧ.
   - Written forms where speech contracts: ಮಾಡೋಕೆ for ಮಾಡಕ್, ನಿಮಗೆ for ನಿಮಿಗ್, ಮೀಟರ್ ಇಲ್ಲ for ಮೀಟ್ರಿಲ್ಲ.
   - Digits, symbols and abbreviations, which the engine expands its own way.

   Fix: write what is said, in Kannada script. The colloquial rules in SKILL.md and the respellings in `pronounce.tsv` do this.

2. **The engine maps a letter the Hindi way.** This is rarer, and specific to the letter. On eleven_v4 the measured one is ಋ: ಕೃಷ್ಣ came out "Krishna" (front vowel), where Kannada says "Krushna". Respelt ಕ್ರುಷ್ಣ, it says "ru".

   Fix: a respelling rule in `hazards.tsv`, applied before the text goes to the engine.

## The fix ladder

Go down the ladder only as far as you need:

1. **Kannada script for every Kannada word and name.** English may stay in Latin.
2. **Spell it as said.** Use the spoken form (SKILL.md core moves), the clipped name (ವಿಧಾನ್ ಸೌಧ), and fused forms where they are approved (ಮೀಟ್ರಿಲ್ಲ). Write numbers as words.
3. **Respell around the engine's bias.** Use the per-engine rules in `hazards.tsv`, such as ಋ → ರು.
4. **Inline IPA, for one stubborn word.** eleven_v3 and eleven_v4 accept IPA between slashes in the text (`/raːma/`). In the probe, IPA gave the same result as the script for words the engine already says right. Use it only when steps 1-3 fail.
5. **Pronunciation dictionary.** Export the approved respellings as a PLS file and upload it to ElevenLabs once. Every script and agent then gets the fixes, even text that skipped this skill.
6. **Change the engine or voice.** Do this when a voice keeps failing a whole class of sounds. Run the probe on the candidate first.

## Status by engine

`hazards.tsv` holds one row per hazard and one status column per engine. The status values are:

| Status | Meaning | What to do with the text |
|---|---|---|
| ok | Measured or heard right | nothing |
| fix | Wrong as written; respelling approved by ear | always respell |
| candidate | Wrong as written; respelling measured to work, not yet approved by ear | flag it; respell when the speaker agrees |
| fails | Wrong, no fix yet | flag every occurrence; rephrase around it |
| untested | Not checked | listen to rare sounds (ಃ, ಜ್ಞ, final ಂ) before release |
| error | Never send this to an engine (digits, symbols, abbreviations) | rewrite as words |

Measured on eleven_v4 / Benne (13 Dec 2026):

| Hazard | Probe | Result |
|---|---|---|
| Final -a dropped Hindi-style (ರಾಮ → Raam) | P01, P02 | ok: final a kept on every name |
| ಳ, ಣ, ಟ/ಡ vs ಲ, ನ, ತ/ದ | P04-P06 | ok: retroflex contrast clear (F3 200-800 Hz lower) |
| Double consonants | P07 | ok: ಮೊನ್ನೆ nasal 150 ms vs ಮೊನೆ 70 ms |
| ಋ said "ri" | P09 | candidate: ರು respelling gives "ru" |
| ಃ, ಜ್ಞ, final ಂ, short ಎ/ಒ, initial glide, aspiration | P03, P08, P10-P15 | untested: needs a native ear |

## Commands

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts script.txt                 # text for the engine on stdout, hazards on stderr
python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts --candidates script.txt    # also apply measured-but-unapproved fixes
python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts --strict script.txt        # exit 1 on digits, symbols, abbreviations
python3 "$SKILL_DIR/scripts/kn_colloquial.py" pls > kannada.pls              # ElevenLabs pronunciation dictionary
```

`tts` runs `normalize` first. It then applies the approved rows of `pronounce.tsv`, including Latin-to-Kannada rows (Kanteerava → ಕಂಠೀರವ), and the engine fixes. Finally it lists what is left: `[ERROR]` must be fixed, `[fix?]` is a candidate respelling, `[listen]` is a sound to check by ear, and `[check]` is a Latin word that looks like Kannada.

## Probing a new engine or voice

The probe in `tests/pronunciation_probe.tsv` has 15 short lines, one per hazard. Where a line holds two spellings, the plain one comes first and the candidate fix second. A run costs about 330 ElevenLabs credits for one take.

1. Generate all lines in one take, joined with `[pause]`, and keep the word timestamps.
2. Measure what can be measured. Compare F2 for ri/ru, F3 for retroflex/dental, and durations for doubled consonants and final vowels. The repo's `tools/` folder has the Praat script. The meter confirms contrasts; it cannot judge accent.
3. Have a native speaker mark every line in a listening sheet: right, wrong, or the second spelling is better.
4. Record the verdicts in a new status column in `hazards.tsv`, and add any new respellings to `pronounce.tsv`.

## Rules for the tables

- Only a native speaker's ear moves a row to `approved` (in `pronounce.tsv`) or to `fix` (in `hazards.tsv`). A measurement alone gives `candidate`.
- A correction to one word is one row. Never generalise it into a rule without the speaker's check.
- A row says which engine and voice it was heard on, and the date.
