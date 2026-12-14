# Pronunciation hazards by engine

One row per way an engine can get Kannada wrong. `find` is the letter pattern, `fix_to` its respelling, and each engine column holds a status from pronunciation.md.

| id | find | fix_to | scope | eleven_v4 | note |
|---|---|---|---|---|---|
| vocalic-r | ೃ | ್ರು | rare | candidate | ಋ-sign. Engine says Hindi "ri" (ಕೃಷ್ಣ F2 1745 Hz); respelt ಕ್ರುಷ್ಣ gives Kannada "ru" (F2 1258 Hz). Measured on Benne 2026-12-13; native ear check pending. |
| vocalic-r-letter | ಋ | ರು | rare | candidate | Same as vocalic-r, for the independent letter (ಋಷಿ → ರುಷಿ). |
| visarga | ಃ |  | rare | untested | ದುಃಖ came out with a held k (145 ms closure), like ದುಕ್ಖ. Pick the spelling by ear. |
| jnya | ಜ್ಞ |  | rare | untested | ಜ್ಞಾನ and ಜ್ನಾನ sounded alike to the meter; Kannada "jñāna" vs Hindi "gyaan" needs an ear. |
| anusvara-final | ಂ(?![ಀ-೿]) | ಮ್ | rare | ok | Word-final ಂ (ಮೇಡಂ). Native ear, places probe 2026-12-13: ಮಲ್ಲೇಶ್ವರಂ, ಶೇಷಾದ್ರಿಪುರಂ, ಕೆ ಆರ್ ಪುರಂ said with the m; keep the ಂ, never clip it. |
| schwa-final |  |  | common | ok | Final -a kept on ರಾಮ, ಭೀಮ, ಅರ್ಜುನ, ಕರ್ಣ (about 200 ms of a after the last consonant). No Hindi "Raam". Inline IPA gave the same result. |
| retroflex |  |  | common | ok | ಳ/ಲ, ಟ/ತ, ಡ/ದ contrasts all present (F3 200-800 Hz lower on the retroflex). ಣ retroflex too. |
| gemination |  |  | common | ok | ಮೊನ್ನೆ nasal 150 ms vs ಮೊನೆ 70 ms; ಹತ್ತು closure 200 ms. |
| short-e-o |  |  | common | untested | Short ಎ/ಒ vs long ಏ/ಓ (ಎರಡು/ಏಳು, ಕೊಡು/ಓದು). Needs an ear. |
| initial-glide |  |  | common | untested | ಏನು already starts with a y-like glide on Benne; ಯೇನು respelling only lengthens it. |
| aspiration |  |  | common | untested | ಭಾಷೆ vs ಬಾಷೆ: is the aspirated form too bookish for a casual voice? |
| digits | [0-9೦-೯] |  | error | error | Spell numbers out the way the persona says them (tts.md section 2). |
| symbols | [₹%&@#+=/\\*•()\[\]{}] |  | error | error | Write symbols as words; brackets and bullets break prosody. |
| abbreviation | (?:ಡಾ\|ಕಿ\.ಮೀ\|ರೂ\|Dr\|Mr\|Mrs\|Ms\|Rs\|km\|kg)\. |  | error | error | Expand abbreviations: ಡಾಕ್ಟರ್, ಕಿಲೋಮೀಟರ್, ರೂಪಾಯಿ. |
