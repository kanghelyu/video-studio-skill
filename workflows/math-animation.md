# Production line A · Math animation (3b1b grade)

> Core: **motion of real mathematical objects** — not formulas slapped onto the screen; the mathematical structure itself moves. Transforms first, fades second, every motion carries mathematical meaning.

> **The animation is the mathematics** (owner standing order 2026-10-26: 必须要是真的动画，不能只是ppt).
> Iteration is a point moving and a trace growing; a cobweb is drawn stroke by stroke; a parameter
> sweep animates; an orbit accumulates; a set is folded, stretched or carved step by step. A scene
> whose mathematical content would survive as a printed figure with text fades is a slide, not a
> film, and is rejected. Every scene must be able to name its carrying motion: **what moves, along
> what path, during which cue**. If the honest answer is "the labels fade in", rebuild the scene.

---

## 0. When to take this line

- Geometric transformations, function graphs, the complex plane, vector fields, topological deformation, group actions, eigenvalues, manifolds, probability distributions
- Decision key: **the subject on screen is the mathematical object itself**, not text or a screen recording. Only "showing a derivation line by line" → **B Academic explainer**.

---

## 1. Dependencies

```bash
vs doctor --workflow math   # Python venv (numpy/Pillow/fontTools) / ffmpeg / LaTeX(dvipng) / TTS
```

---

## 2. Production process

### 2.1 Concept breakdown

Before any code, answer three questions: (1) **what mathematical fact should this frame make the viewer "see"?** (one sentence, verifiable); (2) **what motion expresses it?** (transform / growth / rotation / projection / tracing); (3) **what does the viewer believe before, and after?** (the cognitive gap = the video's value). Write the intent into every scene of `storyboard.md`; **delete any scene without an intent**.

### 2.2 Scene scaffold

```bash
vs new <slug> --workflow math
```
Generates `scene.py` (the only file you write) plus `pick_scenes.py` and `animate.py`; full templates live in `templates/` and the scaffold produces them — do not retype.

### 2.3 Animation code contract

`scene.py` must: import `from vslib import *` (`Cam`, `ease`, `ease_out`, `panel`, `arrow`, `FontBook`, `draw_formula`); define each scene as a function returning a frame sequence (or follow the `render.py` convention); keep **all geometry in math coordinates**, mapped to screen through `Cam`; obey the safe areas in `aesthetics/design.md` §Composition. Full signatures and constants: `references/code-contract.md`.

### 2.4 Formula rendering

```python
from latex import render_png
img = render_png(r"e^{i\pi} + 1 = 0", color="#f7c948", dpi=600)
```
Formulas are compiled, never drawn — law owned by SKILL.md §3; on this line the chain is LaTeX→dvipng. dpi ≥ 600 (4K source, still sharp at 1080p); multicolor via `\textcolor{vsyellow}{...}` (xcolor verified); semantic colours per `aesthetics/design.md` §Colour; compilation is cached — the same formula never recompiles.

### 2.5 Palette

`midnight` (default): `THEME = vslib.palette("midnight")`.

### 2.6 Render and composite

```bash
vs render --project <dir>          # frame-by-frame render → video.mp4
vs mix    --project <dir>          # voiceover + subtitles + BGM → final.mp4
vs qc     --project <dir>          # QC gate (F/F2/F3 all live here)
vs layoutcheck --project <dir>     # run F3 alone: which label sits how many pixels off center in which box
```

### 2.7 Does one cue fit this formula (how to write formulas in narration)

One line of `narration.srt` is simultaneously the **subtitle** and the **spoken script**: `$...$` is converted to spoken words by `mathspeech`, then handed to TTS. So the **speech length** of one cue is set by the formula's complexity, not by character count — measured (the table was measured on this machine with the then-current Qwen3-TTS/Serena; after the engine switched to VoxCPM2, the same 24-character prose sentence measured 5.12s — same order of magnitude, but **any re-voiced film must re-check every cue's duration with `vs tts --report`**; the duration table is a property of the voice track, not of the script):

| What the cue contains | Measured speech |
|---|---|
| One prose sentence (14–20 characters) | 2.9 – 5.4s |
| One displayed formula (integral / sum / a single fraction) | 7.4 – 9.2s |
| Four-term series $\sin x+\frac{\sin3x}{3}+\frac{\sin5x}{5}+\cdots$ | 14.5s |

The dwell cap is 7.0s (9.0s for cards containing formulas), therefore:

1. **One cue speaks one formula**; series, polynomials, and expressions with more than two operators are **split item by item into several cues**, and the picture grows at exactly the same rhythm (`scene_*(t, dur)` takes only proportions, so adding cues requires no animation changes).
2. **The displayed formula belongs on screen; the voice never reads it** (SKILL.md §3: the screen carries the object, the voice the meaning). Measured: reading `x_{n+1}=x_n-\eta\nabla f` symbol by symbol takes 8.7s while the canvas already draws it at 92px — narration like "the gradient points uphill, so we step down" is the whole job. The cue that introduces a formula must have that formula on the canvas before the sentence starts (the beat is the cue start, so draw it in the previous beat or at `u(B,i,...)`), and no sentence may use a symbol the frame has not shown yet.
3. **Formulas appear one at a time, each explained as it lands** — never a wall of typeset results waiting to be talked over (that is a slide, not a film). The reveal order is the explanation order: a formula enters at the beat its cue starts, the voice says what it does, and only then may the next one enter; a formula the film has finished with fades or retreats to make room. If the frame needs three formulas visible at once to make sense, the scene is carrying too many ideas — split the scene.
   **Owner verdict 2026-10-26 (ep1 exponent-law frame):** a formula must not enter dark and linger dim — it appears at its cue's beat already at **full brightness** (讲一个亮一个, light each one as it is spoken). A multi-row explanation splits so each row lights on its own cue; and a card that needs reading gets a hold, not a rushed cue.
4. **For films mixing Chinese and English, set the language from the whole script**: a pure-formula cue carries no Chinese-character clue, so per-cue `auto` classifies it as English, and a Chinese film suddenly says "4 over pi times …" mid-way. Check the spoken table with `vs say --report`; if what is read aloud is not in the film's language, this is the bug. (The owner's standing order since 2026-10-26: this series is narrated entirely in English, so the script is English-only.)
4. A cue that reads too slowly (below 2.0 characters/second) is a **bad track**: re-recorded automatically, keeping the fastest take; only if the redo is still slow is the script too long — split per items 1/2.

### 2.8 Silence on this line

Silence scheduling and `[[hold]]` mechanics: `references/genre-grammar.md` (the narration standard) and the engine's timeline gates (`references/qc-gates.md`). What this line adds, and the failure it came from:

- Measured history: dynsys-01/02 shipped scenes at **99-100% speech** — a podcast playing over pictures. The later "fix" hit a density number by packing cues at the minimum gap and banking every leftover second at the scene end. Both are the same mistake: a quota instead of a decision about where the viewer needs air.
- **The default is back-to-back**: cues at the engine's gap floor, scene tail ~0.5 s. Grant a short hold only where the eye has work — while the construction is drawn, when a formula worth reading is up, after a theorem lands. Low-information moments (attributions, transitions, cards already read) get none. Both failure modes are real: a podcast over pictures, and a film that stops to breathe where there is nothing to look at.
- If two conclusions arrive back to back, the second gets its own build-up, not a comma.
- **Never buy silence by simplifying the construction**: the derivation is still drawn in full, the camera still moves, the cobweb is still drawn leg by leg.

---

## 3. The 3b1b design philosophy (must be internalized)

1. **Transform over appear**: circle to square is a `Transform` interpolation; never fade out and in.
2. **Keep traces**: during deformation, leave a ghost of the original (alpha 35).
3. **Color is identity**: one colour per mathematical object, kept across scenes; deformation does not change it (unless the meaning does).
4. **Slow is fast**: key transforms 1.5–2s; delete a scene rather than compress it.
5. **Let the viewer predict**: question → hold 1.5s → reveal; the picture stays static during the hold.
6. **No decoration**: delete all meaningless particles, light effects, and decorative borders.

---

## 4. Typical scene templates

### 4.1 Function graph
Axes alpha 60, tick labels 28; the curve "grows" left to right with `ease_out` (0.9s); key points as dots + labels (stagger 0.12s); the x-interval under discussion: vertical lines + a highlight band.

### 4.2 Geometric transformation
Interpolate vertices with `ease_in_out`; keep a ghost of the source shape at alpha 35, faded out after 1.0s; transform parameters (angle / scale ratio) shown in sync via subtitle.

### 4.3 Complex plane
Unit circle alpha 60; rotation `ease_in_out` 0.8s; points in semantic colours; trajectories as dashed lines at alpha 90.

### 4.4 Vector field / flow field
Arrows via `vslib.arrow`, density ≤ 24×14; normalize lengths, encode magnitude by colour; the whole field flows slowly (period ≥ 6s; no fast flicker).

### 4.5 The five hard rules of this line (measured on the linear-det sample)

1. **What gets transformed must be the mathematical object itself**, not text. Transform every grid line point by point (`apply(mat, p)`); only then is the deformation the viewer sees the transform itself.
2. **The grid must be bright and thick enough**: `width=1` plus the palette's `grid` colour is nearly invisible at 1080p and the whole "the grid is bending" premise fails. Measured working values: grid `width=2`, alpha ≈205; axis lines `width=4`, alpha ≈240.
3. **The viewport must overcover the frame**: `RANGE * UNIT` must exceed the half-diagonal, else the plane shows a visible edge on camera and looks like a texture map. At 1920 width, `UNIT=150, RANGE=8` is safe.
4. **The title yields**: pin it upper-left (`anchor="lm"`, around `(110, 118)`); the mathematical object owns the center of the frame. A centered title fights the object and splits the frame in half.
5. **A readout must cite its source**: numbers like `面积 = 2.00` get a leader line to the shape they measure (`tag()`); floating in the top-right corner is decoration.
6. **A stopped shot must breathe**: `finish(..., breath=0.007)` — complete stillness for 3 seconds reads as "the render froze".
7. **Formula height is ink-box height**: two lines of `\det\begin{pmatrix}...\end{pmatrix}` at 56px are thin as dust; the measured value is 116px. Mixed text containing Chinese goes through `vslib.formula_line` (`references/code-contract.md` §7.1).

---

## 5. QC

The eight gates and their thresholds are owned by `references/qc-gates.md`; `vs qc` runs them. Gate 8 is unique to this line: **mathematical correctness** — every numeric assertion spot-verified with `python -c`. **F3 (optical centering)** is on the chain too: labels in chips, cards, and panels are boxed by ink and placed by ink (`references/code-contract.md` §2.5); a gap between ink center and box center > 1.5 design pixels fails outright.

---

## 6. Common failure modes

| Failure | Symptom | Fix |
|---|---|---|
| Formula stretched from an image | Blurry when zoomed | dvipng at dpi≥600 |
| Meaningless motion | Viewer does not know what to look at | Return to §2.1, restore the intent |
| Too much decoration | Flashy but unreadable | Delete every non-information element |
| Transform too fast | Viewer cannot follow | ≥1.5s |
| Colors swapped at random | Object no longer recognizable | One object, one colour |
| Three-line subtitle | Too much reading load | Split the copy |
| Pure-white subtitle | Glaring, steals the frame | Spec: `aesthetics/design.md` §Subtitles |

---

## 7. Post-completion RSI actions (mandatory)

RSI commands are owned by the skill map (SKILL.md §5). On this line record with `--workflow math` and the axes `clarity/typography/subtitle/composition/timing/audio/correctness` (`correctness` is gate 8's numeric spot-check), then `vs rsi regress --add <dir>`. Every defect becomes a lesson card; before the next similar task **read `vs rsi report` first**.
