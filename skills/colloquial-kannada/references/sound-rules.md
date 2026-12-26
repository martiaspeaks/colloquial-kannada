# Sound rules: why spoken Kannada is shorter

Most word-by-word corrections are the same few changes. Check a new word against these before adding it to the lexicon.

## The changes

1. **A short vowel after the first syllable drops.** ಅ, ಇ or ಉ between two single consonants: ಅವರು → ಅವ್ರು, ಮದುವೆ → ಮದ್ವೆ, ಯಾರದೇ → ಯಾರ್ದೇ. The first syllable never loses its vowel.
2. **A double consonant left next to another consonant becomes single.** ಎಲ್ಲರೂ → ಎಲ್ರೂ, ಸುಮ್ಮನೆ → ಸುಮ್ನೆ.
3. **The last ಉ or ಎ drops before another word and stays at a pause.** ಕೆಳಗೆ ತಳ್ಳು → ಕೆಳಗ್ ತಳ್ಳು, but "ಅದು ಕೆಳಗೆ." This is the "half consonant" at the end of a word.
4. **Two parts of a place name join.** ಹೊಸ + ಕೋಟೆ → ಹೊಸ್ಕೋಟೆ, ದೇವನ + ಹಳ್ಳಿ → ದೇವ್ನಳ್ಳಿ.

If dropping the vowel would put three consonants together, speakers shorten it instead of dropping it. Two neighbouring vowels do not both drop.

## Where the vowel stays

- The ಇ of the dative: ಯಾರಿಗೆ, ನಿಮಗೆ (ನಿಮಿಗೆ).
- Next to ಯ: ವಿಷಯ, ಜಯನಗರ್.
- The ಇ of past verbs: ಹೇಳಿದ, ಮಾಡಿದೆ.
- Many nouns, including Sanskrit ones: ಗೋಪುರ, ಕಮಲ, ಅಳತೆ, ರಚನೆ. (ತರಕಾರಿ and ಸಂಬಳ do shorten: ತರ್ಕಾರಿ, ಸಂಬ್ಳ.)
- ಮನೆ inside another word: ಅರಮನೆ, ನಮ್ಮನೆ.
- English words: ಮೀಟರು, ನಂಬರು.
- The plural -ಗಳು (ಗಿಡಗಳು, not ಗಿಡಗ್ಳು), verbs in -ವೆ (ಬರುತ್ತವೆ), and -ನೇ/-ನೂ added for emphasis (ಅಂತನೇ).

The tendency is not exceptionless, so no one should apply change 1 to every word. `sound_patterns.tsv` cuts it into narrow patterns, each with a status. `approved` patterns change text. `candidate` patterns are only suggestions until a native speaker has approved them. When unsure, keep the vowel: a full vowel sounds careful, a wrongly dropped one sounds wrong.

## Sources

- IndicVoices (AI4Bharat, CC BY 4.0), "exactly as spoken" transcripts: about 3,200 unscripted clips from Bengaluru and Old Mysore districts, checked 2026-12-25. Shortened forms win where the patterns apply (ಅವ್ರು 136, ಅವರು 26; ಮಕ್ಳು 21, ಮಕ್ಕಳು 4; ಮದ್ವೆ 10, ಮದುವೆ 5) and never appear on most plurals or on ತುಂಬನೇ.
- Harold Schiffman, *A Reference Grammar of Spoken Kannada* (1983), 1.3.3 to 1.3.7, pp. 17-21: final vowel before a pause, vowel deletion, cluster reduction. It also advises keeping the vowel in doubt.
- William Bright, *An Outline of Colloquial Kannada* (1958): the description Schiffman relies on.
- D. N. S. Bhat, *Sound Change* (2001), p. 66, for the Mysore dialect (ಕುದುರೆ → ಕುದ್ರೆ, ಬಾಗಿಲು → ಬಾಗ್ಲು); known here only through a quotation.
- *A Manual of Modern Kannada* (Heidelberg, HASP, open access), ch. 28 "Colloquialisms", pp. 279-284: contracted case and verb endings. It stresses that there is no single standard spoken Kannada, so native corrections win. Example: it gives ನಿಮ್ಗೆ, and this skill uses ನಿಮಿಗೆ on a native speaker's correction.
- L. Manjulakshi, "A Comparative Phonology of Mysore District Kannada Dialects", *Language in India* 3 (2003): ಅರಿಸಿಣ → ಅರ್ಸ್ಣ. Its other changes (ಹತ್ತು → ಅತ್ತು, ದಿನ → ಜಿನ) are rural and are not used here.
