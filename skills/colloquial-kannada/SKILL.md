---
name: colloquial-kannada
description: Write, convert and check spoken, conversational Kannada (ಆಡುಭಾಷೆ) instead of bookish written Kannada, e.g. "ಮುಗಿದ್ಮೇಲೆ" not "ಮುಗಿದ ನಂತರ", "ಮಾಡ್ತೀನಿ" not "ಮಾಡುತ್ತೇನೆ". Use for voice-agent and chatbot replies, TTS scripts, dubbing, reel or ad voiceovers, film or series dialogue, WhatsApp-style or Kanglish (romanized) chat, for fixing words a Kannada TTS voice mispronounces, and for cleaning or normalizing Kannada STT transcripts. Triggers on "colloquial Kannada", "spoken Kannada", "conversational Kannada", "Bengaluru Kannada", "Kanglish", "natural Kannada", "not textbook Kannada", "Kannada voice agent", "Kannada TTS/STT", "Kannada pronunciation", "mispronounced".
metadata:
  version: "0.1.0"
---

# Colloquial Kannada

Models default to written, textbook Kannada (ಗ್ರಾಂಥಿಕ). People do not talk like that. This skill makes the agent produce the spoken register (ಆಡುಭಾಷೆ), and gives a deterministic script to check and fix text before it reaches a TTS engine, and to clean STT output.

`SKILL_DIR` is the folder holding this file. The tool is `python3 "$SKILL_DIR/scripts/kn_colloquial.py"`.

## Defaults (unless the user says otherwise)

- **Variety:** urban Bengaluru / Old Mysore spoken Kannada. Other regions: `references/dialects.md`.
- **Politeness:** ನೀವು forms, polite but relaxed (ಹೇಳಿ, ಬನ್ನಿ, ಮಾಡ್ತೀರಾ). Switch to ನೀನು only for friends, peers, kids, or when the brief asks.
- **Code-mixing:** medium. English nouns and verb stems where a Bengaluru speaker would use them (ಟೈಮ್, ಆಫೀಸ್, ಕ್ಯಾನ್ಸಲ್ ಮಾಡಿ, ಲೇಟ್ ಆಯ್ತು), but the grammar is always Kannada. See `references/discourse.md`.
- **Script:** Kannada script for anything spoken by TTS. Romanized only when the output is chat text the user asked for in Kanglish (`references/romanized.md`).
- **Numbers:** spelled out in Kannada words for amounts and counts (ಮುನ್ನೂರ್ ನಲವತ್ತು ರೂಪಾಯಿ, ಮೂರ್ ದಿನ). Use English-style numbers (ಫೈವ್ ಹಂಡ್ರೆಡ್) only at high code-mix or when the brand asks. Never digits in TTS text.
- **Word-final virama:** write ಏನ್, ಒಂದ್, ಟೈಮ್ freely. That is the default for chat and for TTS. Change it only if the TTS probe in `references/tts.md` shows your engine mishandles it.

## The core moves

Most of the bookish feel comes from a small set of forms. Fix these and the text sounds spoken. Full tables: `references/morphology.md`; word list: `references/lexicon.tsv`.

| Bookish | Spoken | What changes |
|---|---|---|
| ಮಾಡುತ್ತೇನೆ / ಮಾಡುತ್ತೇವೆ | ಮಾಡ್ತೀನಿ / ಮಾಡ್ತೀವಿ | -ುತ್ತ- contracts to -್ತ-, -ಏನೆ/-ಏವೆ become -ಈನಿ/-ಈವಿ |
| ಮಾಡುತ್ತಿದ್ದೇನೆ | ಮಾಡ್ತಿದ್ದೀನಿ | progressive contracts, ದ್ದ stays double in every verb |
| ಆಗುತ್ತದೆ / ಬರುತ್ತದೆ | ಆಗುತ್ತೆ / ಬರುತ್ತೆ | -ಅದೆ drops; the ು stays on purpose (not ಆಗ್ತೆ) |
| ಮಾಡುವುದಿಲ್ಲ | ಮಾಡಲ್ಲ | negative future |
| ಮಾಡಲಿಲ್ಲ | ಮಾಡ್ಲಿಲ್ಲ | vowel drops before ಲಿಲ್ಲ |
| ಮಾಡಲು / ಮಾಡುವುದಕ್ಕೆ | ಮಾಡಕ್ | purpose infinitive (not ಮಾಡೋಕೆ) |
| ಮಾಡುವುದು / ಮಾಡುವ | ಮಾಡೋದು / ಮಾಡೋ | -ುವ- becomes -ೋ- |
| ಮಾಡಬೇಕು / ಮಾಡಬಹುದು | ಮಾಡ್ಬೇಕು / ಮಾಡ್ಬೋದು | modals contract |
| ಮಾಡಿದರೆ / ಆದರೂ / ಹೇಳಿದರು | ಮಾಡಿದ್ರೆ / ಆದ್ರೂ / ಹೇಳಿದ್ರು | ದರ → ದ್ರ |
| ಮುಗಿದ ನಂತರ / ಮುಗಿದ ಮೇಲೆ | ಮುಗಿದ್ಮೇಲೆ | fuses into one word |
| ಆಯಿತು / ಆಯಿತೇ? | ಆಯ್ತು / ಆಯ್ತಾ? | |
| ಮಾಡಿಕೊಂಡು / ತೆಗೆದುಕೊಳ್ಳಿ / ತೆಗೆದುಕೊಳ್ಳಬೇಡಿ | ಮಾಡ್ಕೊಂಡು / ತಗೊಳ್ಳಿ / ತಗೋಬೇಡಿ | -ಇಕೊ- contracts (ತಗೋಬೇಡಿ preferred; the converter gives ತಗೊಳ್ಬೇಡಿ, also fine) |
| ನನಗೆ / ನಿನಗೆ / ನಿಮಗೆ / ಅವನು / ಅವರು | ನಂಗ್ / ನಿಂಗ್ / ನಿಮಿಗ್ / ಅವ್ನ್ / ಅವ್ರ್ | pronouns contract; ಅವ್ನು / ಅವ್ರು at a pause. Datives drop the final ೆ and say ಗ half before the next word (ನಂಗ್ ಗೊತ್ತಿಲ್ಲ, ನಿಮಿಗ್ ಕಾಲ್ ಮಾಡ್ತೀನಿ); keep ನಂಗೆ / ನಿಮಿಗೆ only at sentence end. Not ನಿಮ್ಗೆ |
| ನನ್ನ ಹೆಸರು / ನಿಮ್ಮ ಆರ್ಡರ್ / ನಮ್ಮ ಬೀದಿ / ನಿನ್ನ ಜೊತೆ | ನನ್ ಹೆಸ್ರು / ನಿಮ್ ಆರ್ಡರ್ / ನಮ್ ಬೀದಿ / ನಿನ್ ಜೊತೆ | possessive shortens before a noun only |
| ಮನೆಯಲ್ಲಿ / ಬೀದಿಯಲ್ಲಿ / ಬೆಂಗಳೂರಿನಲ್ಲಿ | ಮನೇಲಿ / ಬೀದೀಲಿ / ಬೆಂಗ್ಳೂರಲ್ಲಿ | locative contracts. ಮನೇಲಿ is ಮನೇಲ್ before another word (ಮನೇಲ್ ಇದ್ದಾರೆ) |
| ಮನೆಗೆ ಹೋಗು / ಅವರಿಗೆ ಹೇಳಿ | ಮನೆಗ್ ಹೋಗು / ಅವ್ರಿಗ್ ಹೇಳಿ | "to" ends in a half ಗ್ before another word, stays ಗೆ at a pause |
| ಕೆಲಸವನ್ನು / ಅದನ್ನು | ಕೆಲಸಾನ / ಅದನ್ನ | accusative shortens or drops |
| ಎಂದು / ಏಕೆಂದರೆ / ಆದ್ದರಿಂದ | ಅಂತ / ಯಾಕಂದ್ರೆ / ಅದಕ್ಕೆ | connectives swap |
| ತಿಳಿದಿಲ್ಲ / ಇಂದು / ಬಹಳ | ಗೊತ್ತಿಲ್ಲ / ಇವತ್ತು / ತುಂಬಾ | everyday words swap |
| ಅಲ್ಲವೇ? / ಹೌದೇ? | ಅಲ್ವಾ? / ಹೌದಾ? | question tags use -ಆ |
| ಮೀಟರ್ ಇಲ್ಲ | ಮೀಟ್ರಿಲ್ಲ | one approved exception. English words do not fuse with ಇಲ್ಲ: ನಂಬರ್ ಇಲ್ಲ, ಡ್ರೈವರ್ ಇಲ್ಲ stay apart |
| ಜನರು / ಮಕ್ಕಳು / ಮದುವೆ / ಕೆಲಸ / ಕಡಿಮೆ | ಜನ್ರು / ಮಕ್ಳು / ಮದ್ವೆ / ಕೆಲ್ಸ / ಕಡ್ಮೆ | a short vowel after the first syllable drops, by pattern only: see `references/sound-rules.md` |
| ಒಳಗೆ ಬನ್ನಿ / ಮೂರು ದಿನ | ಒಳಗ್ ಬನ್ನಿ / ಮೂರ್ ದಿನ | the last vowel drops before another word, stays at a pause |
| ಫಾಲೋ ಮಾಡಿ ಗುರು / ಬನ್ನಿ ಮಗಾ | ಫಾಲೋ ಮಾಡ್ ಗುರು / ಬಾ ಮಗಾ | a friend vocative takes the bare ನೀನು imperative, never polite -ಇ |

## Workflow

### 1. Generating text (agent replies, scripts, dialogue)

1. Think the meaning first, then say it the way a Bengaluru person would say it out loud. Do not write formal Kannada and "translate down"; that leaves formal word order and vocabulary behind.
2. Keep sentences short (one idea, under ~12 words for voice). Spoken Kannada drops subjects when clear, drops ಮತ್ತು (uses -ಊ ... -ಊ or ಆಮೇಲೆ), and puts the verb last.
3. Add the pragmatic layer sparingly: ಸ್ವಲ್ಪ, ಒಂದ್ ನಿಮ್ಷ, ಅಲ್ವಾ, ಅಂತೆ, ಹೂಂ, ಆಯ್ತು, ಸರ್/ಮೇಡಂ (see `references/discourse.md`). One or two per turn, not every line.
4. Run the linter on the draft and fix every flag (or keep it on purpose):

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" lint draft.txt
```

5. For a voice pipeline, also follow `references/tts.md` (numbers, English words, virama-final words, pauses) and `references/pronunciation.md`.
6. Before any TTS call, run the final text through the pronunciation layer, send what it prints, and fix every `[ERROR]` and `[check]` it reports:

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts script.txt > for_engine.txt
```

7. For voice lines, also run `suggest` before spending credits. It lists the spoken forms the sound patterns predict but no native speaker has approved. Show those words to the user in one list instead of waiting for them to be heard wrong:

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" suggest script.txt
```


### 2. Converting existing formal text

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" convert input.txt            # grammar + neutral word swaps
python3 "$SKILL_DIR/scripts/kn_colloquial.py" convert --level mix input.txt  # also English code-mix swaps (ಸಮಯ→ಟೈಮ್)
```

The converter is rule-based. It fixes morphology reliably but cannot rewrite formal *phrasing* (ವಾಸಿಸುತ್ತೀರಿ should become ಇರೋದು, not ವಾಸಿಸ್ತೀರಿ). After converting, read every line and rephrase anything a person would not say. Use it as a safety net after LLM generation, not as the generator.

### 3. Cleaning STT transcripts

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize transcript.txt              # unify spelling variants (ಮಾಡ್ತಿನಿ→ಮಾಡ್ತೀನಿ)
python3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize --to formal transcript.txt  # approximate formal form, for search/analytics only
```

Details, evaluation and keyword boosting: `references/stt.md`.

### 4. Kanglish (romanized) output

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" roman --style chat text.txt   # ಮುಗಿದ್ಮೇಲೆ → mugidmele
```

All commands read stdin when no file is given and write to stdout.

## Building a voice agent with this skill

Read `references/agent-prompt.md`: a ready system prompt with few-shot pairs for the LLM, and the pipeline (STT → normalize → LLM → lint/convert → TTS).

## Rules that are easy to get wrong

- Contract the **grammar**, not every word. ನೀರು, ಊಟ, ಮನೆ stay as they are.
- Do not mix registers in one turn: ನೀವು with ಬಾ, or ಮಾಡ್ತೀನಿ next to ಮಾಡುತ್ತೇನೆ.
- English words keep Kannada grammar: ಕ್ಯಾನ್ಸಲ್ ಮಾಡ್ತೀನಿ, never "I will cancel ಮಾಡ್ತೀನಿ".
- English words stay whole: never fuse or clip them into the next Kannada word (ನಂಬರ್ ಇಲ್ಲ, not ನಂಬ್ರಿಲ್ಲ). The only approved exception so far is ಮೀಟ್ರಿಲ್ಲ.
- Avoid Sanskrit-heavy formal words where a common word exists: ಪ್ರಾರಂಭಿಸು → ಶುರು ಮಾಡು, ಸಹಾಯ ಮಾಡುತ್ತೇನೆ → ಹೆಲ್ಪ್ ಮಾಡ್ತೀನಿ / ಸಹಾಯ ಮಾಡ್ತೀನಿ, ವಾಸಿಸು → ಇರು.
- Slang (ಮಗಾ, ಮಚ್ಚಾ, ಗುರು, ಲೇ) only for friend-register characters. Never in a brand or service voice unless asked.
- Regional forms (ಐತೆ, ಐತಿ, ಮಾಡಾಕತ್ತೀನಿ) only when that region is asked for. Do not blend dialects.
- **Kanglish voice lines** (an English line with Kannada in it): every Kannada word and place name goes in Kannada script; only the English stays in Latin. A Kannada name in Latin letters gets English vowels from the TTS engine: "Kanteerava" comes out Khan- or Can-teerava, where ಕಂಠೀರವ keeps the short ಕ of ಕನ್ನಡ. Spell names the way they are said, not the way they are signposted: ವಿಧಾನ್ ಸೌಧ, not ವಿಧಾನ ಸೌಧ.
- A user's romanized correction ("madguru", "metrilla") is a pronunciation. Turn it into Kannada script (ಮಾಡ್ ಗುರು, ಮೀಟ್ರಿಲ್ಲ) before it goes to the engine or the lexicon.

## Keeping it improving

When a word comes out wrong on the engine, read `references/pronunciation.md` first: most mispronunciations are spelling that does not match speech, not the engine. Add the fix to `references/pronounce.tsv` (status `approved` only once the speaker has heard it right), or to the engine's column in `references/hazards.tsv` for a letter-level bias.

When the user corrects a word, record it with `python3 "$SKILL_DIR/scripts/kn_colloquial.py" learn <written> <spoken>`. It adds the lexicon row and a test together, undoes both if any test breaks, and says which sound pattern predicts the form. Use `--kind preword` for a form used only before another word. Spelling variants go in `references/variants.tsv`; run the `test` command after that.

Then look for the pattern behind the correction in `references/sound-rules.md`. Ask the user about the pattern with three or four sibling words, not about one word at a time, and set its row in `references/sound_patterns.tsv` to `approved` only after they agree. Never widen one correction into a rule without that check. Native-speaker corrections beat these rules; the tables are a starting point, not an authority.
