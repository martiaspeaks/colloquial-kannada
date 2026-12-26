# Kanglish: romanized colloquial Kannada

Used in WhatsApp, Instagram comments, captions and chat agents where users type Kannada in Latin letters. There is no standard; these are the most common conventions.

## Conventions (chat style)

- Write it as it is said, contracted: "mugid mele", "madtini", "bartini", "gottilla", "aytha?".
- Long vowels are usually not marked: ಮಾಡ್ತೀನಿ → madtini (not maadteeni). Mark them only where a word becomes ambiguous (kaalu "leg" vs kalu "steal").
- Retroflex and dental are not distinguished: ಟ/ತ → t, ಡ/ದ → d, ಳ/ಲ → l, ಣ/ನ → n.
- ಶ/ಷ → sh, ಚ → ch, ಜ → j, ಂ → n (m before p/b/m).
- Many people write "th" for ತ and "dh" for ದ (aytha, gotthilla). Follow the user's own spelling if they have one.
- Word breaks follow speech, not grammar: "madkond bandhe" or "madkondbande" are both seen; prefer separating at natural pauses.
- English words stay in English spelling: "order cancel madtini", "time ge barthini".

## Examples

| Kannada script | Chat Kanglish |
|---|---|
| ಊಟ ಆಯ್ತಾ? | oota aytha? / uta ayta? |
| ಏನ್ ಮಾಡ್ತಿದ್ದೀಯ? | en madtiddiya? |
| ಕೆಲ್ಸ ಮುಗಿದ್ಮೇಲೆ ಕಾಲ್ ಮಾಡ್ತೀನಿ | kelsa mugid mele call madtini |
| ನಂಗ್ ಗೊತ್ತಿಲ್ಲ ಗುರು | nang gottilla guru |
| ಸಖತ್ತಾಗಿದೆ ಮಗಾ | sakkath agide maga |
| ನಾಳೆ ಬರ್ತೀನಿ ಅಂತ ಹೇಳಿದ | naale bartini anta helda |

`kn_colloquial.py roman --style chat` gives a mechanical first pass (ಮುಗಿದ್ಮೇಲೆ → mugidmele). Edit word breaks and English words by hand. `--style plain` keeps long vowels (aa, ee, oo) for readers who want them.

## Reading Kanglish input

When the user writes in Kanglish, the agent can reply in Kanglish. If the reply goes to TTS, write it in Kannada script instead (TTS engines read Kanglish as English).
