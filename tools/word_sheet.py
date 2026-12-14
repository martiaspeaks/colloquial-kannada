#!/usr/bin/env python3
"""Build a listening sheet for a list of names voiced in one TTS take.

    python3 tools/word_sheet.py items.tsv words.tsv audio.mp3 "Title" [items2.tsv words2.tsv audio2.mp3] > index.html

items.tsv: id, area, english, kannada (one name per row, in the order spoken).
words.tsv: word<TAB>start<TAB>end from the TTS word timestamps; [pause] rows are skipped.
Each row of the sheet plays just that name. The listener marks it right or wrong, writes how
it should sound, and copies the verdicts back as TSV for references/pronounce.tsv.
With a second take (same ids), each row also gets a "sign" button that plays the other take,
for A/B: the spoken form against the signboard spelling.
"""
import csv
import html
import json
import sys

items_path, words_path, audio, title = sys.argv[1:5]


def timed(items_path, words_path):
    items = list(csv.DictReader(open(items_path, encoding="utf-8"), delimiter="\t"))
    words = []
    for line in open(words_path, encoding="utf-8"):
        w, s, e = line.rstrip("\n").split("\t")
        if not w.startswith("[") and w.strip(".,") and w != "...":
            words.append((w, float(s), float(e)))
    i, spans = 0, []
    for it in items:
        n = len(it["kannada"].split())
        got = words[i:i + n]
        if len(got) != n:
            sys.exit(f"word timing out of step at item {it['id']} {it['kannada']!r}: got {[g[0] for g in got]}")
        if got[0][0].strip(".,") != it["kannada"].split()[0]:  # spelling changed since the take: timing still lines up
            print(f"note: item {it['id']} written {it['kannada']!r}, take said {got[0][0].strip('.,')!r}", file=sys.stderr)
        spans.append([got[0][1], got[-1][2]])
        i += n
    for k, sp in enumerate(spans):  # start a touch early; run to just before the next name
        nxt = spans[k + 1][0] if k + 1 < len(spans) else sp[1] + 0.4
        sp[0] = max(0.0, sp[0] - 0.1)
        sp[1] = max(sp[1], nxt - 0.12) if nxt - sp[1] < 1.2 else sp[1] + 0.3
    return items, spans


items, spans = timed(items_path, words_path)
alt, audio2 = {}, ""
if len(sys.argv) >= 8:
    items2, spans2 = timed(sys.argv[5], sys.argv[6])
    audio2 = sys.argv[7]
    alt = {it["id"]: [it["kannada"], round(a, 2), round(b, 2)] for it, (a, b) in zip(items2, spans2)}

data = [[it["id"], it["area"], it["english"], it["kannada"], round(a, 2), round(b, 2), alt.get(it["id"])]
        for it, (a, b) in zip(items, spans)]
key = "kn-sheet-" + "".join(c for c in title.lower() if c.isalnum())[:40]

print(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="A listening sheet for names voiced by a Kannada text-to-speech voice. Each row plays one name in Kannada script with its English spelling, and takes a verdict and a note on how it should sound. Verdicts copy out as a table. Like a pronunciation checklist.">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Kannada:wght@400;700&family=Figtree:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0e1116);--ink:light-dark(#111418,#eceff3);--mute:light-dark(#5b6470,#9aa3ae);--line:light-dark(#e3e6ea,#262b33);--card:light-dark(#f6f7f9,#151a21);--red:#e6261f;--blue:#0a5cff;--green:#00a05a;--amber:#ffb400}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}html,body{{margin:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.5 Figtree,"Noto Sans Kannada",system-ui,sans-serif;overflow-x:clip}}
.band{{padding:clamp(20px,4vw,48px) max(5vw,16px)}}.wrap{{max-width:1100px;margin:0 auto}}
h1{{font-size:clamp(32px,5vw,48px);line-height:1.05;margin:0 0 10px;font-weight:800}}
.lede{{margin:0;color:var(--mute);max-width:64ch}}.lede b{{color:var(--ink)}}
.bar{{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px;align-items:center}}
.bar button,.out button{{min-height:44px;padding:0 18px;border-radius:22px;border:0;background:var(--ink);color:var(--bg);font:700 15px Figtree,sans-serif;cursor:pointer}}
.bar button.alt{{background:transparent;color:var(--ink);border:1px solid var(--line)}}
h2{{font-size:22px;margin:28px 0 10px;display:flex;gap:12px;align-items:center}}
h2 button{{min-height:36px;padding:0 14px;border-radius:18px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:600 14px Figtree,sans-serif;cursor:pointer}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:10px}}
.it{{display:grid;grid-template-columns:48px minmax(0,1fr);gap:12px;align-items:center;padding:12px;border-radius:12px;background:var(--card);border-left:6px solid var(--c,var(--line))}}
.it.ok{{--c:var(--green)}}.it.bad{{--c:var(--red)}}.it.now{{outline:3px solid var(--blue)}}
.pl{{width:48px;height:48px;border-radius:50%;border:0;background:var(--ink);color:var(--bg);font-size:18px;cursor:pointer}}
.sg{{min-height:36px;margin-top:6px;padding:0 12px;border-radius:18px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:600 13px Figtree,"Noto Sans Kannada",sans-serif;cursor:pointer}}
.kn{{font:700 22px/1.3 "Noto Sans Kannada",sans-serif}}.en{{color:var(--mute);font-size:14px}}
.v{{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}}
.v label{{display:inline-flex;align-items:center;gap:5px;min-height:40px;padding:0 12px;border:1px solid var(--line);border-radius:20px;background:var(--bg);font-size:14px;cursor:pointer}}
.v input[type=radio]{{width:16px;height:16px;accent-color:var(--blue)}}
.v input[type=text]{{flex:1 1 100%;min-height:40px;padding:0 10px;font:16px Figtree,"Noto Sans Kannada",sans-serif;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}}
button:focus-visible,input:focus-visible{{outline:3px solid var(--blue);outline-offset:2px}}
.out{{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:24px}}
textarea{{width:100%;min-height:120px;margin-top:10px;font:14px/1.5 ui-monospace,Menlo,monospace;padding:12px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink)}}
.small{{font-size:14px;color:var(--mute)}}
</style></head><body>
<section class="band"><div class="wrap">
<h1>{html.escape(title)}</h1>
<p class="lede">{len(data)} names, one take on ElevenLabs eleven_v4, voice Benne, {"respelled the way people say them. The small sign button plays the signboard spelling from the earlier take, to compare" if alt else "written in Kannada script the way they appear on signboards"}. Play each one. <b>Mark it wrong and type how it should sound</b> (in Kannada, or Kanglish is fine), then copy the verdicts back to Claude.</p>
<div class="bar"><button type="button" id="all">Play all</button><button type="button" class="alt" id="stop">Stop</button><span class="small" id="count"></span></div>
<div id="list"></div>
<div class="out"><button type="button" id="copy">Copy my verdicts</button><span class="small" id="msg"></span></div>
<textarea id="tsv" readonly aria-label="Verdicts as a table"></textarea>
</div></section>
<audio id="au" src="{html.escape(audio)}" preload="auto"></audio><audio id="au2" src="{html.escape(audio2)}" preload="none"></audio>
<script>
{{
const D = {json.dumps(data, ensure_ascii=False)};
const KEY = {json.dumps(key)};
const esc = s => String(s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
let saved = {{}}; try {{ saved = JSON.parse(localStorage.getItem(KEY) || "{{}}"); }} catch (e) {{}}
const areas = [...new Set(D.map(d => d[1]))];
const list = document.getElementById("list");
list.innerHTML = areas.map(a => `<h2>${{esc(a)}} <button type="button" data-area="${{esc(a)}}">Play ${{esc(a)}}</button></h2><div class="grid">` +
  D.filter(d => d[1] === a).map(([id,,en,kn,,,alt]) => `<div class="it" id="it-${{id}}">
   <button class="pl" type="button" data-id="${{id}}" aria-label="Play ${{esc(en)}}">▶</button>
   <div><div class="kn">${{esc(kn)}}</div><div class="en">${{esc(en)}}</div>${{alt ? `<button class="sg" type="button" data-sign="${{id}}">▶ sign: ${{esc(alt[0])}}</button>` : ""}}
   <div class="v"><label><input type="radio" name="v-${{id}}" id="v-${{id}}-ok" value="ok">Right</label><label><input type="radio" name="v-${{id}}" id="v-${{id}}-bad" value="wrong">Wrong</label>
   <input type="text" id="n-${{id}}" placeholder="How it should sound"></div></div></div>`).join("") + `</div>`).join("");
for (const [id] of D) {{ const s = saved[id] || {{}}; if (s.v) {{ const r = document.querySelector(`input[name="v-${{id}}"][value="${{s.v}}"]`); if (r) r.checked = true; }} if (s.n) document.getElementById(`n-${{id}}`).value = s.n; }}
const au = document.getElementById("au"), au2 = document.getElementById("au2");
let stop2 = 0;
au2.addEventListener("timeupdate", () => {{ if (stop2 && au2.currentTime >= stop2) {{ au2.pause(); stop2 = 0; }} }});
let queue = [], stopAt = 0, cur = null;
function mark(id) {{ document.querySelectorAll(".it.now").forEach(e => e.classList.remove("now")); if (id) {{ const el = document.getElementById("it-" + id); el.classList.add("now"); el.scrollIntoView({{block:"nearest"}}); }} }}
function next() {{
  const id = queue.shift(); if (!id) {{ cur = null; mark(null); au.pause(); return; }}
  const d = D.find(x => String(x[0]) === String(id)); cur = id; stopAt = d[5]; mark(id);
  au.currentTime = d[4]; au.play().catch(() => {{}});
}}
au.addEventListener("timeupdate", () => {{ if (cur && au.currentTime >= stopAt) {{ au.pause(); queue.length ? setTimeout(next, 350) : (cur = null, mark(null)); }} }});
document.addEventListener("click", e => {{
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.sign) {{ queue = []; cur = null; au.pause(); const d = D.find(x => String(x[0]) === b.dataset.sign); stop2 = d[6][2]; au2.currentTime = d[6][1]; au2.play().catch(() => {{}}); }}
  else if (b.dataset.id) {{ au2.pause(); queue = [b.dataset.id]; next(); }}
  else if (b.dataset.area) {{ queue = D.filter(d => d[1] === b.dataset.area).map(d => d[0]); next(); }}
  else if (b.id === "all") {{ queue = D.map(d => d[0]); next(); }}
  else if (b.id === "stop") {{ queue = []; cur = null; au.pause(); mark(null); }}
}});
const tsv = document.getElementById("tsv"), count = document.getElementById("count");
function collect() {{
  const out = {{}}, rows = ["id\\tenglish\\twritten\\tverdict\\tshould_sound"]; let n = 0, bad = 0;
  for (const [id,,en,kn] of D) {{
    const r = document.querySelector(`input[name="v-${{id}}"]:checked`), note = document.getElementById(`n-${{id}}`).value.trim();
    out[id] = {{v: r ? r.value : "", n: note}};
    const el = document.getElementById("it-" + id); el.classList.toggle("ok", r?.value === "ok"); el.classList.toggle("bad", r?.value === "wrong");
    if (r || note) {{ n++; if (r?.value === "wrong") bad++; rows.push([id, en, kn, r ? r.value : "", note.replace(/\\t/g, " ")].join("\\t")); }}
  }}
  try {{ localStorage.setItem(KEY, JSON.stringify(out)); }} catch (e) {{}}
  tsv.value = rows.join("\\n"); count.textContent = `${{n}} of ${{D.length}} marked, ${{bad}} wrong`;
}}
list.addEventListener("change", collect); list.addEventListener("input", collect); collect();
document.getElementById("copy").addEventListener("click", async () => {{
  collect(); const m = document.getElementById("msg");
  try {{ await navigator.clipboard.writeText(tsv.value); m.textContent = "Copied"; }}
  catch (e) {{ tsv.focus(); tsv.select(); m.textContent = "Select the text below and copy it"; }}
}});
}}
</script></body></html>""")
