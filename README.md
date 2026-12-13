# Colloquial Kannada (ಆಡುಭಾಷೆ ಕನ್ನಡ)

A Claude skill that makes AI write Kannada the way people actually speak it, not the way textbooks write it.

LLMs default to written, bookish Kannada. Put that through a TTS voice and it sounds like a news reader. This skill gives the model the spoken forms, plus a small script that checks and fixes text before it reaches a voice engine.

| Textbook | Spoken (what this skill writes) |
|---|---|
| ಕೆಲಸ ಮುಗಿದ ನಂತರ ನಿಮಗೆ ಕರೆ ಮಾಡುತ್ತೇನೆ. | ಕೆಲಸ ಮುಗಿದ್ಮೇಲೆ ನಿಮಿಗ್ ಕಾಲ್ ಮಾಡ್ತೀನಿ. |
| ನನಗೆ ಅದರ ಬಗ್ಗೆ ತಿಳಿದಿಲ್ಲ. | ನಂಗ್ ಅದರ ಬಗ್ಗೆ ಗೊತ್ತಿಲ್ಲ. |
| ನಾನು ಅಲ್ಲಿಗೆ ಹೋಗಲು ಆಗುವುದಿಲ್ಲ. | ನಾನು ಅಲ್ಲಿಗೆ ಹೋಗಕ್ ಆಗಲ್ಲ. |
| ಊಟ ಆಯಿತೇ? | ಊಟ ಆಯ್ತಾ? |
| ಅವರು ಹೇಳಿದರು ಎಂದು ನಾನು ಮಾಡಲಿಲ್ಲ. | ಅವ್ರು ಹೇಳಿದ್ರು ಅಂತ ನಾನು ಮಾಡ್ಲಿಲ್ಲ. |

Use it for voice agents and chatbots, TTS scripts, reels and ad voiceovers, dubbing and dialogue, Kanglish chat, and cleaning up Kannada speech-to-text transcripts.

## Install

### Claude Code (plugin)

```bash
claude plugin marketplace add martiaspeaks/colloquial-kannada
claude plugin install colloquial-kannada@colloquial-kannada
```

### Claude Code (plain skill)

```bash
git clone https://github.com/martiaspeaks/colloquial-kannada.git
cp -r colloquial-kannada/skills/colloquial-kannada ~/.claude/skills/
```

### Claude.ai / Claude desktop

Zip the skill folder so the folder itself is the top entry of the zip:

```bash
git clone https://github.com/martiaspeaks/colloquial-kannada.git
cd colloquial-kannada/skills && zip -r ../../colloquial-kannada.zip colloquial-kannada -x "*/tests/*"
```

Then on claude.ai go to Customize → Skills → Add → Upload skill and pick `colloquial-kannada.zip`.

### Any other LLM

The skill is plain files. Copy the system prompt in [`agent-prompt.md`](skills/colloquial-kannada/references/agent-prompt.md) into your agent, and run the script below on its replies. The script is Python 3.10+ with no dependencies.

## The script

```bash
S=skills/colloquial-kannada/scripts/kn_colloquial.py

python3 $S lint draft.txt                 # flag bookish forms, suggest spoken ones
python3 $S convert input.txt              # rewrite written Kannada as spoken
python3 $S convert --level mix input.txt  # also swap in everyday English words (ಸಮಯ → ಟೈಮ್)
python3 $S normalize transcript.txt       # clean STT output: one spelling per word
python3 $S roman --style chat text.txt    # Kannada script → Kanglish (mugidmele)
python3 $S test                           # run the regression cases
```

`convert` fixes grammar reliably but cannot reword formal phrasing (ವಾಸಿಸುತ್ತೀರಿ should become ಇರೋದು, not ವಾಸಿಸ್ತೀರಿ). Use it as a safety net after the model writes, not as the writer.

## What's inside

```
skills/colloquial-kannada/
  SKILL.md                  how the agent should write; core rules
  references/
    morphology.md           written → spoken tables (verbs, pronouns, cases)
    lexicon.tsv             word and phrase swaps, by register
    discourse.md            particles, fillers, politeness, English code-mixing
    dialects.md             Mandya, North Karnataka, coastal (only when asked)
    tts.md                  writing for TTS, test lines, verified engines
    stt.md                  normalizing transcripts, evaluation
    romanized.md            Kanglish conventions
    agent-prompt.md         ready system prompt for a voice agent
    variants.tsv            STT spelling variants
  scripts/kn_colloquial.py  lint / convert / normalize / roman / test
  tests/cases.tsv           regression cases
```

## Scope and limits

- **Default variety:** urban Bengaluru / Old Mysore spoken Kannada, polite ನೀವು register, moderate English mixing.
- **Reviewed by:** one native Bengaluru speaker so far. The regional notes in `dialects.md` are unreviewed. Corrections welcome.
- **TTS verified on:** ElevenLabs `eleven_v4` with one Kannada voice. Other engines: run the test lines in `tts.md` first.
- **Rule-based:** the converter uses hand-written rules, so it will miss forms and occasionally misfire on rare nouns. `lint` shows every change, so review its output.

## Contributing

Native speakers are the point of this project. If a form sounds wrong, see [CONTRIBUTING.md](CONTRIBUTING.md): most fixes are one row in `lexicon.tsv` plus one test case.

## License

[MIT](LICENSE)
