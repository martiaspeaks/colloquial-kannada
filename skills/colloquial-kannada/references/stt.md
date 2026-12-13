# Colloquial Kannada and STT

Speech recognition on spoken Kannada has three recurring problems. None of them is fixed by the model alone.

## 1. Spelling variation

The same spoken word comes back spelled several ways across calls and engines: ಮಾಡ್ತೀನಿ / ಮಾಡ್ತಿನಿ / ಮಾಡ್ತೀನೀ, ಅಲ್ವಾ / ಅಲ್ವ, ಸಖತ್ / ಸಕತ್. Some engines also "correct" spoken forms back to written ones (ಮಾಡುತ್ತೇನೆ) or write English words in Latin in one call and Kannada script in the next.

Fix: run every transcript through

```bash
python3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize transcript.txt
```

It applies NFC, strips zero-width joiners, maps entries in `references/variants.tsv`, and unifies the long/short vowel in common verb endings. Add new variants to `variants.tsv` as you see them in logs.

Choose one target and stick to it:
- `--to none` (default): canonical colloquial spelling. Best for showing transcripts, subtitles, training data.
- `--to colloquial`: also converts any written-register forms the engine produced into spoken ones.
- `--to formal`: approximate written Kannada. Only for keyword search, analytics or a downstream system that only understands formal Kannada. It is lossy; never show it to users.

An LLM does not need either: modern LLMs read colloquial Kannada fine. Pass the normalized colloquial transcript straight to the agent.

## 2. Code-mixed words

English words inside Kannada speech (ಕ್ಯಾನ್ಸಲ್, ಆರ್ಡರ್, ರಿಫಂಡ್) are the most error-prone part of the transcript, and usually the most important words for intent.

- If the engine supports keyword / phrase boosting or a custom vocabulary, load your product's English terms and their Kannada-script spellings (both forms).
- Normalize script: decide whether English words are stored in Latin or Kannada script, and map the other to it in post-processing (extend `variants.tsv` with lines like `cancel	ಕ್ಯಾನ್ಸಲ್`).

## 3. Evaluation

Word error rate punishes spelling variation that is not an error. Before computing WER or CER:

1. Normalize **both** reference and hypothesis with the same `normalize` settings.
2. Report CER as well as WER; Kannada's agglutination (ಮಾಡ್ಕೊಂಡ್ಬಿಟ್ಟೆ is one word) makes WER harsh.
3. Build the test set from real colloquial speech in your domain (calls, voice notes), not read-aloud formal text. 30 to 60 minutes across several speakers, ages and regions is enough to compare engines.
4. Keep a separate slice for code-mixed utterances and track it on its own; that is where engines differ most.

## 4. Closing the loop

When the agent hears something and the reply is wrong because of the transcript, log the audio, the transcript and the corrected text. Every repeated fix becomes a line in `variants.tsv` (spelling) or a boosted term (vocabulary). This file grows into the domain's real colloquial dictionary over a few weeks of traffic.
