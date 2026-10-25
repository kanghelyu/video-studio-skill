# Production line E · Knowledge explainer (general)

> Core: **visual explanation of a concept**. Take this line when no exact formula typesetting, no real operation, and no character-driven narrative are needed.
> This is the **default line** covering business, popular science, tutorials and concept explainers. A film whose job is to *sell* the thing goes to the product line (F); a film whose job is to teach using it stays here.

---

## 0. When to take this line

- General science popularization, business intros, process explanations, concept explainers
- No formulas (or only a few expressible in plain words), no software operation, no narrative

---

## 1. Dependencies

```bash
vs doctor --workflow explainer
```
Python venv ✅ / ffmpeg ✅ / TTS ✅ / BGM ✅

---

## 2. Production process

### 2.1 One claim

**The whole film says exactly one thing.** Write this at the top of `brief.md`:

```
Claim: <one sentence — the single conclusion the viewer should remember after watching>
```

If one sentence cannot hold it → split it into two videos.

### 2.2 Structure

```
Hook     0–8s     Throw out a counter-intuitive question/fact (must be concrete, no "did you know")
Promise  8–15s    Tell the viewer what they gain by watching to the end
Body     15–85%   As many points as the argument needs, usually few
Close    last 10% Return to the claim and give one actionable sentence
```

**Each point the film makes must be visible** — a point with no picture is deleted, not narrated over. Do not pad the point count for coverage; coverage is not a goal (`references/genre-grammar.md`).

### 2.3 Choosing the visualization

| What you express | What you use |
|---|---|
| Composition / share | Stacked bar / pie (**only 2–3 slices**) |
| Process | Horizontal step bar + arrows |
| Comparison | Two-column table (≤4 rows) |
| Trend | Line chart (≤3 lines) |
| Hierarchy | Indented tree (≤3 levels) |
| Relations | Node-link graph (≤7 nodes) |
| Orders of magnitude | Log scale bar + reference object |
| Timeline | Horizontal axis + event points (≤6 points) |

**Chart laws**
- One chart, one message; at most 7 elements on the chart
- Axes at alpha 60, tick label font size 28
- Label only what is necessary; the narration carries the rest
- Data uses semantic colors, **never rainbow**
- Numbers get thousands separators, units get symbols

### 2.4 Text typesetting

- No frame should need a paragraph; if you cannot say it in a breath, split it
- Points are **short noun phrases**, never full sentences (the subtitles carry the sentences)
- Title takes the `heading` role, body text the `body` role
- Emphasized words take the `accent` role + a semantic color

### 2.5 Rhythm

Give the points roughly even room; the one that carries the claim home may hold
longer. Inside each point the order is fixed: the title, then what changes, then
the consequence. After that, stay still and let the viewer read.

**Static frames ≥ 1.5× the motion** (`aesthetics/motion.md` §2).

---

## 3. Cover and chapter cards

- Cover: title (display font size) + one subtitle line, occupying ≤ 40% of the frame
- Chapter card: number (large, semantic color) + chapter name, held long enough to read

---

## 4. BGM

```bash
vs bgm --project <dir> --mood focus
```
- Volume `-26dB`, voice `-14dB` (the voice must sit ≥12dB above the BGM)
- A loop with a simple melody; songs containing vocals are forbidden
- BGM never breaks at a scene cut (one continuous bed)

---

## 5. Common failure modes

| Failure | Fix |
|---|---|
| Too much to say | Cut down to the one claim |
| Narration with no picture | Delete it or give it a visualization |
| Chart has too many elements | Cut to ≤7 |
| Rainbow palette | Switch to semantic colors |
| Text in paragraphs | Rewrite as short noun phrases |
| Too few static frames | still ≥ motion × 1.5 |
| Cover crammed full | ≤40% of the frame |
