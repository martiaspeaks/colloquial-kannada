# Writing colloquial Kannada for TTS

A TTS engine reads exactly what you write. If the text says ಮಾಡುತ್ತೇನೆ, it says ಮಾಡುತ್ತೇನೆ. So the colloquial form must be in the text itself, spelled the way it is said. These rules are engine-agnostic; verify each on your engine with the probe set below before trusting it.

## 1. Spelling

- Use Kannada script, NFC normalized, no zero-width joiners (run `normalize` on the final text).
- Write contracted forms with the virama (್): ಮಾಡ್ತೀನಿ, ಮುಗಿದ್ಮೇಲೆ, ಹೋಗ್ಬೇಕು.
- **Virama at word end** (ಏನ್, ಒಂದ್, ಟೈಮ್, ಸಖತ್) is where engines differ most: some say it cleanly, some add a vowel ("ಏನು", "ಟೈಮು"), some stall. If your engine adds a vowel:
  - for Kannada words, join to the next word (ಏನ್ಮಾಡ್ತಿದ್ದೀರಾ) or write the full form (ಏನು) and accept the slightly fuller sound;
  - for English words, ending with -ಉ is authentic Kannada pronunciation anyway (ಟೈಮು, ಫೋನು), so it is acceptable for a casual voice.
- English words: write them in Kannada script (ಆಫೀಸ್, ಕ್ಯಾನ್ಸಲ್) for one consistent Kannada accent. Write them in Latin only if the engine switches to a natural English accent mid-sentence and you want that. Test both.
- Avoid abbreviations and symbols: write ರೂಪಾಯಿ not ₹, ಡಾಕ್ಟರ್ not ಡಾ., ಕಿಲೋಮೀಟರ್ not ಕಿ.ಮೀ.
- **Mixed English and Kannada lines** ("Next ride, ವಿಧಾನ್ ಸೌಧ. ಫಾಲೋ ಮಾಡ್ ಗುರು, ಮೀಟ್ರಿಲ್ಲ."): English can stay in Latin, but every Kannada word and place name must be in Kannada script. In Latin, the engine reads a Kannada name with English vowels (Kanteerava → Khan/Can-teerava, Vidhana Soudha with a full final -a, "Follow maadi" kept bookish).

## 2. Numbers, dates, times

Spell them out the way the persona would say them. Never leave digits for the engine to expand: it will choose formal Kannada number words, or English, unpredictably.

| Context | Kannada-style | English-style (common in Bengaluru) |
|---|---|---|
| Price ₹500 | ಐನೂರು ರೂಪಾಯಿ | ಫೈವ್ ಹಂಡ್ರೆಡ್ ರುಪೀಸ್ |
| Time 10:30 | ಹತ್ತೂವರೆ | ಟೆನ್ ಥರ್ಟಿ |
| Date 5 Dec | ಡಿಸೆಂಬರ್ ಐದು | ಡಿಸೆಂಬರ್ ಫಿಫ್ತ್ |
| Phone number | digit by digit, grouped (ಒಂಬತ್ತು ಎಂಟು ಏಳು, ...) | (nine eight seven ...) in Kannada script |
| OTP / codes | digit by digit with a comma between groups | same |
| Counts | ಎರಡ್ ದಿನ, ಮೂರ್ ಜನ | rarely English |

Pick one style per product and write it into the agent prompt.

## 3. Prosody through punctuation

- One idea per sentence, under ~12 words. Long Kannada sentences with chained participles (ಮಾಡಿ, ಹೋಗಿ, ತಗೊಂಡು, ...) make engines run out of breath and flatten intonation.
- Comma = short pause; full stop = falling end; `?` = rising; `...` = trailing / hesitation (use sparingly).
- Yes/no questions need the -ಆ ending AND a `?`: ಊಟ ಆಯ್ತಾ?
- Put the address term at the end for warmth: ಆಯ್ತು ಸರ್. ಹೇಳಿ ಮೇಡಂ.
- Avoid brackets, slashes, bullet points and emoji in TTS text.

## 4. Pronunciation fixes

Read `pronunciation.md` first. It covers what a probe measured on eleven_v4, the fix ladder (spelling, respelling, inline IPA, pronunciation dictionary), and how to probe a new voice. In short: the engine reads Kannada letters faithfully, so most errors are text that does not match speech.

When the engine mispronounces a specific word (brand names, place names, a contracted form it keeps "correcting"):
1. Try a respelling first (ಬೆಂಗ್ಳೂರು vs ಬೆಂಗಳೂರು, ಸಖತ್ vs ಸಖತ್ತು).
2. If the engine supports a pronunciation dictionary or alias list (ElevenLabs has pronunciation dictionaries, for example), add the word there so every script gets the fix.
3. Record the fix in `lexicon.tsv` or a project note so the agent writes it that way next time.

Bengaluru place names a native speaker approved on ElevenLabs eleven_v4:

| Write | Not | Note |
|---|---|---|
| ಕಂಠೀರವ | Kanteerava | short ಕ as in ಕನ್ನಡ |
| ವಿಧಾನ್ ಸೌಧ | Vidhana Soudha, ವಿಧಾನ ಸೌಧ | clipped, as said |
| ಮೆಜೆಸ್ಟಿಕ್ | Majestic (inside a Kannada phrase) | ಮೆಜೆಸ್ಟಿಕ್ಗೆ |

## 5. Probe set

Run these through any new engine or voice before production and listen for: added vowels after ್, formal re-expansion, stress on the wrong syllable, English words in the wrong accent.

```
ಹಾಂ, ಹೇಳಿ ಸರ್. ಏನ್ ಹೆಲ್ಪ್ ಬೇಕು?
ಕೆಲ್ಸ ಮುಗಿದ್ಮೇಲೆ ನಿಮಿಗ್ ಕಾಲ್ ಮಾಡ್ತೀನಿ.
ನಂಗ್ ಗೊತ್ತಿಲ್ಲ, ಒಂದ್ ನಿಮಿಷ ಚೆಕ್ ಮಾಡ್ತೀನಿ.
ನಿಮ್ ಆರ್ಡರ್ ನಾಳೆ ಬರುತ್ತೆ, ಟೆನ್ಷನ್ ತಗೋಬೇಡಿ.
ಅವ್ನು ಬರ್ತಾನಂತೆ, ಆದ್ರೆ ಸ್ವಲ್ಪ ಲೇಟ್ ಆಗುತ್ತೆ ಅಲ್ವಾ?
ಊಟ ಆಯ್ತಾ? ಇವತ್ತು ಸಖತ್ ಟ್ರಾಫಿಕ್ ಇತ್ತು.
ನಿಮ್ ಬಿಲ್ ಐನೂರ್ ಐವತ್ತು ರೂಪಾಯಿ ಆಗಿದೆ.
ನಾವು ಆರ್ಡರ್ ಕ್ಯಾನ್ಸಲ್ ಮಾಡ್ಬೋದು, ಆದ್ರೆ ರಿಫಂಡ್ಗೆ ಮೂರ್ ದಿನ ಬೇಕು.
ನಂಗ್ ಇವತ್ತು ಬರೋಕ್ಕಾಗಲ್ಲ, ನಾಳೆ ನೋಡಕ್ ಬರ್ತೀನಿ.
```

## Verified engines

| Date | Engine / model / voice | Result |
|---|---|---|
| 2026-12-13 | ElevenLabs eleven_v4, "Benne - Natural Funny Actor" (lEcOLYA6uGqpioOUzUlR), 15-line pronunciation probe | Measured with Praat: final -a kept on names (ರಾಮ, not Raam); ಳ, ಣ, ಟ, ಡ retroflex; double consonants held. ಋ comes out Hindi "ri" (ಕೃಷ್ಣ); ಕ್ರುಷ್ಣ gives "ru". Inline IPA (/raːma/) sounded the same as the script. Short ಎ/ಒ, ಂ, ಜ್ಞ, ಃ and glides still need a native ear. Details: `pronunciation.md`. |
| 2026-12-13 | ElevenLabs eleven_v4, "Benne - Natural Funny Actor" (lEcOLYA6uGqpioOUzUlR) | Kannada names written in Latin get an English vowel: "Kanteerava" came out as Khan/Can, "Vidhana Soudha" got a full final -a, "Follow maadi" stayed bookish. Write every Kannada word and place name in Kannada script (ಕಂಠೀರವ, ವಿಧಾನ್ ಸೌಧ, ಫಾಲೋ ಮಾಡ್ ಗುರು); English words can stay Latin. Native speaker approved the re-voiced lines. |
| 2026-12-12 | ElevenLabs eleven_v4, "Kampana - Polite Helpful Agent" (wfWsQvhfrjjDqNkSrkBN) | Word-final half consonants say correctly as written: ನಂಗ್, ನಿಮಿಗ್, ಬರಕ್, ನೋಡಕ್. No joining or respelling needed. Native speaker approved lines 2, 3, 9 of the probe. |

## 6. Pipeline

```
LLM reply  →  kn_colloquial.py lint --strict  (fail → regenerate or convert)
           →  kn_colloquial.py convert --level <your level>   (safety net)
           →  kn_colloquial.py normalize      (NFC, strip joiners, unify spellings)
           →  TTS
```

`convert` is idempotent on already-colloquial text, so running it on every reply is safe.
