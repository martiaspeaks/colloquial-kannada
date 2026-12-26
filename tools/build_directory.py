#!/usr/bin/env python3
"""Build the script-free copy of the skill for Anthropic's Claude directory.

The directory accepts only Markdown, text, JSON, YAML and images from
unverified publishers, so this copy drops scripts/ and tests/, turns the TSV
word lists into Markdown tables, and rewrites every passage that tells the
agent to run the script. Every rewrite must match exactly once; if the source
changes, the build fails instead of shipping a stale or half-edited copy.

    python3 tools/build_directory.py          # rebuild directory/colloquial-kannada
    python3 tools/build_directory.py --check  # fail if the built copy is out of date
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills" / "colloquial-kannada"
OUT = ROOT / "directory" / "colloquial-kannada"
REPO = "https://github.com/martiaspeaks/colloquial-kannada"

FULL_NOTE = (f"The full version of this skill on GitHub ({REPO}) adds a rule-based "
             "checker and converter you can run in the pipeline.")

EDITS = {
    "SKILL.md": [
        ("and gives a deterministic script to check and fix text before it reaches a TTS engine, and to clean STT output.",
         "and gives the tables and checks to keep it there, for TTS scripts and for cleaning STT output."),
        ('`SKILL_DIR` is the folder holding this file. The tool is `python3 "$SKILL_DIR/scripts/kn_colloquial.py"`.',
         FULL_NOTE),
        ('4. Run the linter on the draft and fix every flag (or keep it on purpose):\n\n```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" lint draft.txt\n```\n',
         "4. Check the draft against the core moves above and `references/morphology.md`. Every bookish form (ುತ್ತೇನೆ, ಲು, ುವುದಿಲ್ಲ, ದ ನಂತರ, ನನಗೆ) gets its spoken form, or is kept on purpose.\n"),
        ('```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" convert input.txt            # grammar + neutral word swaps\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" convert --level mix input.txt  # also English code-mix swaps (ಸಮಯ→ಟೈಮ್)\n```\n\nThe converter is rule-based. It fixes morphology reliably but cannot rewrite formal *phrasing* (ವಾಸಿಸುತ್ತೀರಿ should become ಇರೋದು, not ವಾಸಿಸ್ತೀರಿ). After converting, read every line and rephrase anything a person would not say. Use it as a safety net after LLM generation, not as the generator.',
         "Go sentence by sentence: apply the core moves and the word swaps in `references/lexicon.md` (the `mix` rows only at medium or high code-mix, e.g. ಸಮಯ→ಟೈಮ್). Then rephrase anything a person would not say: changing endings alone leaves formal *phrasing* behind (ವಾಸಿಸುತ್ತೀರಿ should become ಇರೋದು, not ವಾಸಿಸ್ತೀರಿ)."),
        ('```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize transcript.txt              # unify spelling variants (ಮಾಡ್ತಿನಿ→ಮಾಡ್ತೀನಿ)\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize --to formal transcript.txt  # approximate formal form, for search/analytics only\n```\n',
         "Map every spelling variant to one form with `references/variants.md` (ಮಾಡ್ತಿನಿ→ಮಾಡ್ತೀನಿ), use Unicode NFC, and strip zero-width joiners. Convert to written Kannada only for search or analytics, never for display.\n"),
        ('```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" roman --style chat text.txt   # ಮುಗಿದ್ಮೇಲೆ → mugidmele\n```\n\nAll commands read stdin when no file is given and write to stdout.\n',
         "Follow `references/romanized.md` (ಮುಗಿದ್ಮೇಲೆ → mugidmele).\n"),
        ("(STT → normalize → LLM → lint/convert → TTS)", "(STT → normalize → LLM → check → TTS)"),
        ('6. Before any TTS call, run the final text through the pronunciation layer, send what it prints, and fix every `[ERROR]` and `[check]` it reports:\n\n```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" tts script.txt > for_engine.txt\n```\n',
         "6. Before any TTS call, apply the approved respellings in `references/pronounce.md` and the engine fixes in `references/hazards.md`, and remove every digit, symbol, abbreviation and Kannada word in Latin letters.\n"),
        ('record it with `python3 "$SKILL_DIR/scripts/kn_colloquial.py" learn <written> <spoken>`. It adds the lexicon row and a test together, undoes both if any test breaks, and says which sound pattern predicts the form. Use `--kind preword` for a form used only before another word. Spelling variants go in `references/variants.tsv`; run the `test` command after that.',
         "keep using the corrected form in this conversation. Corrections can also be sent to the project on GitHub."),
        ('7. For voice lines, also run `suggest` before spending credits. It lists the spoken forms the sound patterns predict but no native speaker has approved. Show those words to the user in one list instead of waiting for them to be heard wrong:\n\n```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" suggest script.txt\n```\n',
         "7. For voice lines, also check the draft against the `candidate` rows of `references/sound_patterns.md`. Show the user the words those patterns would change in one list, instead of waiting for them to be heard wrong.\n"),
    ],
    "references/agent-prompt.md": [
        ("  → kn_colloquial.py normalize            # canonical colloquial spelling\n  → LLM with the system prompt below\n  → kn_colloquial.py lint --strict        # on failure: regenerate once, else convert\n  → kn_colloquial.py convert --level mix  # safety net, idempotent\n  → kn_colloquial.py normalize            # NFC, strip joiners\n",
         "  → normalize spelling (references/variants.md, NFC)\n  → LLM with the system prompt below\n  → check against the core moves; regenerate once on failure\n"),
        ("If the stack cannot call Python, port the rules: the regex tables in `kn_colloquial.py` (`PRE_RULES`, `MORPH_RULES`, lexicon from `lexicon.tsv`) translate directly to JavaScript or any regex engine with lookbehind.",
         FULL_NOTE),
    ],
    "references/stt.md": [
        ('Fix: run every transcript through\n\n```bash\npython3 "$SKILL_DIR/scripts/kn_colloquial.py" normalize transcript.txt\n```\n\nIt applies NFC, strips zero-width joiners, maps entries in `references/variants.tsv`, and unifies the long/short vowel in common verb endings.',
         "Fix: normalize every transcript. Apply NFC, strip zero-width joiners, map the entries in `references/variants.md`, and unify the long/short vowel in common verb endings (ಮಾಡ್ತಿನಿ → ಮಾಡ್ತೀನಿ)."),
        ("- `--to none` (default): canonical colloquial spelling.", "- Canonical colloquial spelling (default)."),
        ("- `--to colloquial`: also converts", "- Colloquial: also converts"),
        ("- `--to formal`: approximate written Kannada.", "- Formal: approximate written Kannada."),
        ("with the same `normalize` settings.", "with the same normalization."),
    ],
    "references/tts.md": [
        ("```\nLLM reply  →  kn_colloquial.py lint --strict  (fail → regenerate or convert)\n           →  kn_colloquial.py convert --level <your level>   (safety net)\n           →  kn_colloquial.py normalize      (NFC, strip joiners, unify spellings)\n           →  TTS\n```\n\n`convert` is idempotent on already-colloquial text, so running it on every reply is safe.",
         "```\nLLM reply  →  check against the core moves (fail → regenerate)\n           →  normalize (NFC, strip joiners, unify spellings)\n           →  TTS\n```\n\n" + FULL_NOTE),
    ],
    "references/pronunciation.md": [
        ("## Commands\n\n```bash\n" + chr(10).join([
            'python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts script.txt                 # text for the engine on stdout, hazards on stderr',
            'python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts --candidates script.txt    # also apply measured-but-unapproved fixes',
            'python3 "$SKILL_DIR/scripts/kn_colloquial.py" tts --strict script.txt        # exit 1 on digits, symbols, abbreviations',
            'python3 "$SKILL_DIR/scripts/kn_colloquial.py" pls > kannada.pls              # ElevenLabs pronunciation dictionary',
            "```\n\n`tts` runs `normalize` first. It then applies the approved rows of `pronounce.tsv`, including Latin-to-Kannada rows (Kanteerava → ಕಂಠೀರವ), and the engine fixes. Finally it lists what is left: `[ERROR]` must be fixed, `[fix?]` is a candidate respelling, `[listen]` is a sound to check by ear, and `[check]` is a Latin word that looks like Kannada.\n"]),
         "## Checking a script by hand\n\nBefore voicing: apply the approved rows of `pronounce.tsv`, including Latin-to-Kannada rows (Kanteerava → ಕಂಠೀರವ), and the engine fixes in `hazards.tsv`. Then look for what is left: digits, symbols and abbreviations (rewrite as words), candidate respellings (ask the speaker), rare sounds to check by ear (ಃ, ಜ್ಞ, final ಂ), and Latin words that look like Kannada (write them in Kannada script). " + FULL_NOTE + "\n"),
        ("The probe in `tests/pronunciation_probe.tsv` has 15 short lines", "The probe in the GitHub repo's tests folder has 15 short lines"),
    ],
    "references/romanized.md": [
        ("`kn_colloquial.py roman --style chat` gives a mechanical first pass (ಮುಗಿದ್ಮೇಲೆ → mugidmele). Edit word breaks and English words by hand. `--style plain` keeps long vowels (aa, ee, oo) for readers who want them.",
         "Chat style shortens long vowels (ಮುಗಿದ್ಮೇಲೆ → mugidmele). Plain style keeps them (aa, ee, oo) for readers who want them. Write English words the English way."),
    ],
    "references/morphology.md": [
        ("The script `kn_colloquial.py convert` implements most of the rows marked (auto). Rows without it need judgement.",
         "Rows marked (auto) are regular patterns that apply everywhere. Rows without it need judgement."),
    ],
}


def tsv_to_md(path: Path, title: str, intro: str) -> str:
    rows = [l.split("\t") for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    head, body = rows[0], rows[1:]
    esc = lambda c: c.strip().replace("|", "\\|")
    out = [f"# {title}", "", intro, "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in body:
        r = r + [""] * (len(head) - len(r))
        out.append("| " + " | ".join(esc(c) for c in r[: len(head)]) + " |")
    return "\n".join(out) + "\n"


def build(dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    skill = dest / "skills" / "colloquial-kannada"
    (skill / "references").mkdir(parents=True)
    for f in [SRC / "SKILL.md", *sorted((SRC / "references").glob("*.md"))]:
        rel = f.relative_to(SRC).as_posix()
        text = f.read_text(encoding="utf-8")
        for old, new in EDITS.get(rel, []):
            n = text.count(old)
            if n != 1:
                sys.exit(f"build_directory: {rel}: expected 1 match, found {n}: {old[:60]!r}")
            text = text.replace(old, new)
        for t in ("lexicon", "variants", "pronounce", "hazards", "sound_patterns"):
            text = text.replace(f"{t}.tsv", f"{t}.md")
        for bad in ("kn_colloquial", "python3", "SKILL_DIR", ".tsv"):
            if bad in text:
                sys.exit(f"build_directory: {rel} still mentions {bad!r}; add an edit for it")
        (skill / rel).write_text(text, encoding="utf-8")
    (skill / "references" / "lexicon.md").write_text(tsv_to_md(
        SRC / "references" / "lexicon.tsv", "Lexicon: written → spoken",
        "Word and phrase swaps. `level`: neutral (always), casual (friends), mix (English code-mix). "
        "`kind`: word, phrase, prefix (start of a word), preword (only before another word)."), encoding="utf-8")
    (skill / "references" / "variants.md").write_text(tsv_to_md(
        SRC / "references" / "variants.tsv", "Spelling variants → canonical",
        "STT and chat spellings mapped to one canonical spoken spelling."), encoding="utf-8")

    (skill / "references" / "pronounce.md").write_text(tsv_to_md(
        SRC / "references" / "pronounce.tsv", "Pronunciation respellings",
        "What to send the TTS engine in place of a written form. Use only `approved` rows; "
        "`ipa` is for eleven_v3/v4 inline IPA between slashes."), encoding="utf-8")
    (skill / "references" / "hazards.tsv".replace(".tsv", ".md")).write_text(tsv_to_md(
        SRC / "references" / "hazards.tsv", "Pronunciation hazards by engine",
        "One row per way an engine can get Kannada wrong. `find` is the letter pattern, `fix_to` its respelling, "
        "and each engine column holds a status from pronunciation.md."), encoding="utf-8")

    (skill / "references" / "sound_patterns.md").write_text(tsv_to_md(
        SRC / "references" / "sound_patterns.tsv", "Sound patterns",
        "General vowel-dropping patterns (see sound-rules.md). Apply `approved` rows. "
        "`candidate` rows are suggestions to confirm with a native speaker."), encoding="utf-8")

    (dest / ".claude-plugin").mkdir()
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    icon = ROOT / "assets" / "icon.png"
    if icon.exists():
        shutil.copy(icon, dest / ".claude-plugin" / "icon.png")
        manifest["icon"] = ".claude-plugin/icon.png"
    (dest / ".claude-plugin" / "plugin.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    shutil.copy(ROOT / "LICENSE", dest / "LICENSE")
    (dest / "README.md").write_text(
        "# Colloquial Kannada (Claude directory edition)\n\n"
        "Makes Claude write Kannada the way people speak it (ಮುಗಿದ್ಮೇಲೆ, not ಮುಗಿದ ನಂತರ; ಮಾಡ್ತೀನಿ, not ಮಾಡುತ್ತೇನೆ), "
        "for voice agents, TTS scripts, dubbing, Kanglish chat and STT clean-up.\n\n"
        "This folder is generated from the main skill by `tools/build_directory.py`. It has no scripts. "
        f"The full version, with the rule-based checker and converter, is at {REPO}.\n\n"
        "Install the full version in Claude Code:\n\n"
        "```\n/plugin install colloquial-kannada --marketplace martiaspeaks/colloquial-kannada\n```\n\n"
        "Default variety: urban Bengaluru / Old Mysore, polite register, moderate English mixing. "
        "Corrections from native speakers are welcome as GitHub issues.\n", encoding="utf-8")


if __name__ == "__main__":
    if "--check" in sys.argv:
        import filecmp, tempfile
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / "out"
            build(fresh)
            def same(a, b):
                c = filecmp.dircmp(a, b)
                return not (c.left_only or c.right_only or filecmp.cmpfiles(a, b, c.common_files, shallow=False)[1]) \
                    and all(same(Path(a) / d, Path(b) / d) for d in c.common_dirs)
            if not OUT.exists() or not same(fresh, OUT):
                sys.exit("directory/colloquial-kannada is out of date: run python3 tools/build_directory.py")
        print("directory build is up to date")
    else:
        build(OUT)
        print(f"built {OUT.relative_to(ROOT)}")
