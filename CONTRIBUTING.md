# Contributing

The rules in this skill are only as good as the native speakers who correct them. Corrections are the most valuable contribution.

## Reporting a wrong form

Open an issue with:
- the text the skill produced,
- what a person would actually say,
- where you're from (Bengaluru, Mysuru, Dharwad, ...), since spoken Kannada varies by region.

## Fixing it yourself

Most fixes touch two files in `skills/colloquial-kannada/`:

1. **The rule or word.**
   - A single word or phrase swap goes in `references/lexicon.tsv`: `formal`, `spoken`, `level` (`neutral` / `casual` / `mix`), `kind` (`word` / `phrase` / `prefix` / `preword`), `note`.
   - An STT spelling variant goes in `references/variants.tsv`.
   - A vowel-dropping pattern goes in `references/sound_patterns.tsv` with its rule in `scripts/kn_sound.py`, as `candidate` until a native speaker approves it.
   - A grammar pattern goes in `scripts/kn_colloquial.py` (`MORPH_RULES`). Keep rules ordered and commented.
2. **A test case** in `tests/cases.tsv`: `mode`, `level`, `input`, `expected`.

Then run:

```bash
python3 skills/colloquial-kannada/scripts/kn_colloquial.py test
```

Then rebuild the script-free copy for the Claude directory:

```bash
python3 tools/build_directory.py
```

All cases must pass, and CI fails if `directory/` is out of date. If the build stops with "expected 1 match", you edited a passage that the directory copy rewrites: update the matching entry in `tools/build_directory.py`. If your change breaks an existing case, say why in the PR: maybe the old case was wrong.

If a correction changes the default register, also update the tables in `SKILL.md` and `references/morphology.md` and the examples in `references/agent-prompt.md` so the docs and the script agree.

## Regional varieties

The default is Bengaluru / Old Mysore. Additions for other regions belong in `references/dialects.md` and should not change the default rules. Please say which region you speak.
