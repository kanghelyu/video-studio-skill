# Production line A · Math animation (3b1b grade)

> Core: **motion of real mathematical objects**. Not "slapping formulas onto the screen" — the mathematical structure itself moves.
> Follow the design philosophy of 3b1b (Manim): transforms first, fades second, and every motion carries mathematical meaning.

---

## 0. When to take this line

- Needed visualizations: geometric transformations, function graphs, the complex plane, vector fields, topological deformation, group actions, eigenvalues, manifolds, evolution of probability distributions
- Decision key: **the subject on screen is the mathematical object itself**, not text or a screen recording

If it is only "showing a derivation line by line" → take **B Academic explainer**.

---

## 1. Dependencies

```
vs doctor --workflow math
```
Required: Python venv (numpy/Pillow/fontTools) ✅ / ffmpeg ✅ / LaTeX(dvipng) ✅ / TTS ✅

---

## 2. Production process

### 2.1 Concept breakdown

Before writing any code, answer three questions:
1. **What mathematical fact should this frame make the viewer "see"?** (one sentence, must be verifiable)
2. **What motion expresses it?** (transform / growth / rotation / projection / tracing)
3. **What does the viewer believe before watching, and what should they believe after?** (the cognitive gap = the video's value)

Write these three into the `「意图」`(intent) column of every scene in `storyboard.md`. **Delete any scene without an intent.**

### 2.2 Scene scaffold

```bash
vs new <slug> --workflow math
```
Generates:
```
scene.py       # your animation code (the only file you must write)
pick_scenes.py # scene selector (usually no changes needed)
animate.py     # render driver (usually no changes needed)
```

### 2.3 Animation code contract

`scene.py` must:
- import `from vslib import *` (provides `Cam`, `ease`, `ease_out`, `panel`, `arrow`, `FontBook`, `draw_formula`)
- define each scene as a function returning a frame sequence, or follow the `render.py` convention
- keep **all geometry in math coordinates**, mapped to screen through `Cam`
- obey the safe areas in `aesthetics/composition.md`

Full function signatures and constants: see `references/code-contract.md`.

### 2.4 Formula rendering

```python
from latex import render_png
img = render_png(r"e^{i\pi} + 1 = 0", color="#f7c948", dpi=600)
```

**Laws**
- Formulas **must** go through LaTeX→dvipng; **never** fake them by stitching glyphs in PIL (Σ/∫/√ will give it away)
- dpi ≥ 600 (4K source material, still sharp after scaling to 1080p)
- Color formulas with semantic colors (see `aesthetics/color.md` §3)
- Multicolor formulas use `\textcolor{vsyellow}{...}` (xcolor verified working)
- Compilation is cached; the same formula never recompiles

### 2.5 Palette

The `midnight` palette (default):
```python
from vslib import palette
THEME = palette("midnight")
```

### 2.6 Render and composite

```bash
vs render --project <dir>          # frame-by-frame render → video.mp4
vs mix    --project <dir>          # voiceover + subtitles + BGM → final.mp4
vs qc     --project <dir>          # QC gate (F/F2/F3 all live here)
vs layoutcheck --project <dir>     # run F3 alone: which label sits how many pixels off center in which box
```

### 2.7 Does one cue fit this formula (how to write formulas in narration)

One line of `narration.srt` is simultaneously the **subtitle** and the **spoken script**: `$...$` is converted to spoken words by
`mathspeech`, then handed to TTS. So the **speech length** of one cue is set by the formula's complexity, not by character count —
measured (the table below was measured on this machine with the then-current Qwen3-TTS/Serena; after the engine switched to VoxCPM2, the same 24-character prose sentence
measured 5.12s — same order of magnitude, but **any re-voiced film must re-check every cue's duration with `vs tts --report`**;
the duration table is a property of the voice track, not of the script):

| What the cue contains | Measured speech |
|---|---|
| One prose sentence (14–20 characters) | 2.9 – 5.4s |
| One displayed formula (integral / sum / a single fraction) | 7.4 – 9.2s |
| Four-term series $\sin x+\frac{\sin3x}{3}+\frac{\sin5x}{5}+\cdots$ | 14.5s |

The dwell cap is 7.0s (9.0s for cards containing formulas), therefore:

1. **One cue speaks one formula**, and speaking that formula takes ≤ 8.4s. Series, polynomials, and expressions with more than two
   operators must be **split item by item into several cues**; the picture grows at exactly the same rhythm
   (`scene_*(t, dur)` takes only proportions, so adding cues requires no animation changes).
2. **The displayed formula belongs on screen; the voice never reads it.** Reading `x_{n+1}=x_n-\eta
abla f` symbol by
   symbol takes 8.7s, while the canvas already draws it at 92px — narration like `「梯度朝上，所以我们往下走一步」` ("the gradient points uphill, so we step down")
   is the whole job. Say what the object *does*, what changed, or what follows; the eye reads the symbols. The cue that
   introduces a formula must have that formula on the canvas before the sentence starts (the beat is the cue start, so
   draw it in the previous beat or at `u(B,i,...)`), and no sentence may use a symbol the frame has not shown yet.
   A number may be spoken when the claim turns on the value ("the multiplier is minus one point two five, so the
   two-cycle repels") -- that is a *meaning*, not a transcription
3. **For films mixing Chinese and English, set the language from the whole script**: a pure-formula cue carries no
   Chinese-character clue, so per-cue `auto` classifies it as English, and a Chinese film suddenly says "4 over pi times …"
   mid-way. Check the spoken table with `vs say --report`; if what is read aloud is not in the film's language, this is the bug.
4. A cue that reads too slowly (below 2.0 characters/second) is treated as a **bad track** and re-recorded automatically,
   keeping the fastest take; only if the redo is still slow is the script too long — split per items 1/2 above.


### 2.8 Speech budget and silence (measured, not adjectived)

The failure this rule exists to prevent: dynsys-01/02 shipped scripts whose scenes were **99-100% speech** (measured by
`work/build.py`, which prints a `speech` column per scene). Every second had a voice in it; the animations had no room to
land and the viewer had no room to think. Treat speech as one instrument, not the soundtrack:

- **Density**: speech time / scene time <= 0.72. `build.py` flags a scene above it; a scene at 0.95 is a podcast over pictures.
- **Holds**: a `[[hold 2.4]]` line in both script files reserves silence. It casts no cue, no SRT line and no beat, so the
  picture rests exactly where the voice stopped. Place one after every definition, theorem statement and worked
  conclusion: 1.5-3 s, and up to 4 s after a surprising result. A scene with no holds is not a lecture.
- **Idea rate**: at most one new object per 8-10 s. If two conclusions arrive back to back, the second gets its own
  build-up, not a comma.
- **Motion**: nothing may stand still for more than 6 s inside a scene -- something must grow, move, or be pointed at.
  A scene whose only change is a subtitle appearing is a slide, not an animation.
- **Never buy silence by simplifying the construction.** When a scene feels too fast, the correction is fewer words and
  longer holds -- never a skipped step, a still frame in place of a sweep, or a diagram replaced by a sentence. The
  derivation is still drawn in full; the camera still moves; the cobweb is still drawn leg by leg. Craft is a floor in
  every line, and this line is the one that sets the floor.
- **One frame, one object.** At any instant, the frame shows what the current sentence is about plus what it is being
  compared against. Old results fade or shrink into a corner; they do not stay at full weight. Richness lives in the
  sequence (six things shown over sixty seconds), never in the still (six things at once in the first second).

---

## 3. The 3b1b design philosophy (must be internalized)

1. **Transform over appear**: to go from circle to square, interpolate with `Transform`; never fade the circle out and the square in.
2. **Keep traces**: during deformation, leave a ghost of the original (alpha 35) so the viewer understands where it came from.
3. **Color is identity**: each mathematical object keeps one color throughout. Deformation does not change color (unless the meaning does).
4. **Slow is fast**: give key transforms 1.5–2s; delete a scene rather than compress it.
5. **Let the viewer predict**: ask the question → hold 1.5s → then reveal. The picture stays static during the hold.
6. **No decoration**: delete all meaningless particles, light effects, and decorative borders.

---

## 4. Typical scene templates

### 4.1 Function graph
- Axes at alpha 60, tick label font size 28
- The curve "grows" left to right with `ease_out` (0.9s)
- Key points as dots + labels (stagger 0.12s)
- The x-interval under discussion: vertical lines + a highlight band

### 4.2 Geometric transformation
- Source shape alpha 255 → target alpha 255, interpolating vertices with `ease_in_out`
- Keep a ghost at the original position at alpha 35, fade it out after 1.0s
- Show the transform parameters (angle / scale ratio) in sync via subtitle

### 4.3 Complex plane
- Unit circle at alpha 60
- Rotation with `ease_in_out`, 0.8s
- Points in the plane use semantic colors; trajectories as dashed lines at alpha 90

### 4.4 Vector field / flow field
- Arrows via `vslib.arrow`, density ≤ 24×14
- Normalize lengths, encode magnitude by color
- Animation: the whole field flows slowly (period ≥ 6s; no fast flicker)

### 4.5 The five hard rules of this line (measured on the linear-det sample)

1. **What gets transformed must be the mathematical object itself**, not text. Transform every grid line
   point by point (`apply(mat, p)`); only then is the deformation the viewer sees the transform itself.
2. **The grid must be bright and thick enough**: `width=1` plus the palette's `grid` color is nearly invisible at 1080p,
   and the whole "the grid is bending" premise fails. Worked values measured: grid `width=2`, alpha ≈205,
   axis lines `width=4`, alpha ≈240.
3. **The viewport must overcover the frame**: `RANGE * UNIT` must exceed the half-diagonal, otherwise the plane has
   a visible edge on camera and looks like a texture map. At 1920 width, `UNIT=150, RANGE=8` is a safe value.
4. **The title yields**: pin the title to the upper-left corner (`anchor="lm"`, around `(110, 118)`); the mathematical
   object owns the center of the frame. A centered title fights the object for position and splits the frame into top and bottom halves.
5. **A readout must cite its source**: numbers like `面积 = 2.00` (area = 2.00) get a leader line to the shape they measure
   (`tag()`); floating in the top-right corner is decoration.
6. **A stopped shot must breathe**: `finish(..., breath=0.007)`. Complete stillness for 3 seconds reads
   as "the render froze".
7. **Formula height is ink-box height**: two lines of `\det\begin{pmatrix}...\end{pmatrix}` at
   only 56px are thin as dust; the measured value is 116px. Mixed text containing Chinese characters always
   goes through `vslib.formula_line` (see `references/code-contract.md` §7.1).

---

## 5. QC (8 gates)

`vs qc` checks automatically:
1. Duration alignment (video vs narration vs subtitles)
2. Frame integrity (no missing frames, no black frames)
3. Safe area (nothing out of bounds, subtitle band clean)
4. Glyph coverage (no tofu boxes)
5. Subtitle spec (speed / line count / line breaks / forbidden breaks)
6. Audio (loudness, no clipping, BGM does not overpower the voice)
7. Composition (single focus, occupancy)
8. **Mathematical correctness** (formulas compile, symbols consistent, numeric spot-checks)

Gate 8 is unique to the math line: every numeric assertion must be spot-verified with `python -c`.

**F3 (optical centering)** is on this chain too: labels in chips, cards, and panels must be boxed by ink and placed by ink
(`references/code-contract.md` §2.5); a gap between ink center and box center > 1.5 design pixels fails outright.

---

## 6. Common failure modes

| Failure | Symptom | Fix |
|---|---|---|
| Formula stretched from an image | Blurry when zoomed | Must be dvipng at dpi≥600 |
| Meaningless motion | Viewer does not know what to look at | Return to §2.1, restore the intent |
| Too much decoration | Flashy but unreadable | Delete every non-information element |
| Transform too fast | Viewer cannot follow | ≥1.5s |
| Colors swapped at random | Object no longer recognizable | One object, one color |
| Three-line subtitle | Too much reading load | Split the copy |
| Pure-white subtitle | Glaring, steals the frame | alpha=132 |

---

## 7. Post-completion RSI actions (mandatory)

```bash
vs rsi record --project <dir> --workflow math \
  --axes '{"clarity":..,"typography":..,"subtitle":..,"composition":..,"timing":..,"audio":..,"correctness":..}' \
  --defects "defect one;defect two"
vs rsi regress --add <dir>
```

Every defect is written into a lesson card; before the next similar task you **must first read** `vs rsi report`.
