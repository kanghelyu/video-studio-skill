# Production line B · Academic explainer (every formula fully compiled)

> Core: **every formula must be TeX typesetting compiled for real** — not an image, not stitched glyphs, not an approximation.
> Local toolchain (verified): `latex → dvisvgm/dvipng`, the same lineage as 3b1b's `MathTex`.

---

## 0. When to take this line

- Explaining theorems, papers, derivations, concept definitions, algorithm complexity, physical laws
- Decision key: **the subject is symbols and meaning**; the mathematical objects themselves do not need to move

If the subject is the motion of function graphs / geometric transforms → take **A Math animation**.

---

## 1. Dependencies and verification

```bash
vs doctor --workflow academic
```

Required (all verified on this machine):
- TeX Live 2026: `latex` ✅ (not pdflatex — the dvi chain is faster and supports `--no-fonts` vectorization)
- `dvipng` ✅ (emits color PNGs with an alpha channel directly; the most practical)
- `dvisvgm` ✅ (use it when vector scaling is needed)
- ffmpeg ✅ / Python venv ✅ / TTS ✅

---

## 2. Iron law: **zero compromise on formulas**

Formulas are compiled, never drawn -- that law is owned by SKILL.md §3 (no PIL
`text()`, no stitched Unicode math characters: ∑ ∫ √ ∈ fail on font coverage
and spacing). On this line it additionally forbids:

1. **Never** render a formula small and then upscale it (re-render at the target pixel dpi).
2. **Never** hand-edit the pixels of a formula image.
3. A formula that fails to compile → **stop and fix the TeX**; degrading it to plain text is not allowed.

### 2.1 Standard call

```python
from latex import render_png, measure

# Single-line formula, semantic color, 600dpi
img = render_png(r"\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}",
                 color="#f7c948", dpi=600)

# Multicolor (xcolor, verified)
img = render_png(r"\textcolor{vsyellow}{e^{i\pi}} \textcolor{vsblue}{+\,1} = 0",
                 color="#eef3f8", dpi=600)

# Measure without rendering (for layout)
w, h = measure(r"E = mc^2", dpi=600)
```

### 2.2 Typesetting template

The template `latex.py` uses:
```latex
\documentclass[preview,border=0pt,varwidth=60cm]{standalone}
\usepackage{amsmath,amssymb,bm}
\usepackage{xcolor}
\definecolor{vsyellow}{RGB}{247,201,72}
...
\begin{document}
$ <your formula> $
\end{document}
```

When you need Chinese (Chinese variable names, or comments), add `\usepackage[UTF8]{ctex}` and use `xelatex`.
**Note**: the dvipng chain does not support xelatex; send a Chinese formula through dvisvgm, or move the wording to Latin script wrapped in `\text{}`.

### 2.3 Multi-line alignment

```latex
\begin{aligned}
f(x) &= (a+b)^2 \\
     &= a^2 + 2ab + b^2
\end{aligned}
```
- Align with `&=` — **the equals sign is the anchor**
- Each line at least 90px tall (1080p)
- Revealing line by line: shown lines drop to alpha 90, the current line keeps 255

---

## 3. Production process

### 3.1 Outline → narration script

1. Write the **narration script** first (`script.md`), not the visuals. The
   narration standard -- spine, conclusion, the four bans, 讲人话 -- is owned by
   `references/genre-grammar.md`; read it before the first cue.
   - One sentence = one semantic unit = one subtitle
   - Write the script, then derive its duration backwards with `vs plan --from-script`; never fix a duration and stuff content into it. Measured speech-rate bands live in `references/voice.md`
2. Then assign the **visuals** for each semantic unit:
   - Which formula appears in this unit?
   - Which diagram goes with it (if any)?
   - What emphasis is needed (color / underline / scale-up)?

**Academic pacing is slow and information-rich across the film, never within a
frame.** Two laws that override the outline when they conflict with it:

- **One frame, one object** (Law: see SKILL.md §3). Here that means a frame that
  needs a paragraph to explain itself is a paper page, not a shot.
- **Never buy silence by simplifying the figure** (Law: see SKILL.md §3). Here
  that means: if the argument needs four panels, all four are drawn in sequence
  -- the voice just stops talking over them.

`work/build.py` prints a `speech` column per scene. Treat it as a diagnostic
after the fact: this line has no density target, and a scene is never re-cut to
move the number. What the voice owes the viewer is the step and its conclusion
(`references/genre-grammar.md`), not a share of the runtime.

### 3.2 Shot table (`storyboard.md`)

| # | Time | Narration | Visual | Subtitle | Intent |
|---|---|---|---|---|---|
| 1 | 0.0–4.2 | "我们从一个看似简单的问题开始" ("we begin with a question that looks simple") | Cover: title + subtitle | Same as narration | Establish the problem |

**Every row must carry the `「意图」`(intent) column.** A row without intent = a row to delete.

### 3.3 Subtitles

```bash
python core/timeline.py --script script.md --out narration.srt
```
Or render the PNGs directly with `vslib.subtitle_layer` (recommended — tighter typesetting control).

Subtitle spec: see `aesthetics/subtitle.md` (the speed thresholds in §2 are binding).

### 3.4 Voiceover

```bash
vs tts --project <dir>
```
- Voiceover is this box's resident VoxCPM2 worker and nothing else: the studio
  calls `tts-stack/vox_client.say()`, never a cloud API and never its own
  subprocess. Default mouth `xiaohe_max` (Chinese), `xiaohe_en` for an English
  script; `vs voices` lists the four donor clips and `vs doctor` proves them.
- Vox has no rate/loudness/pitch knob and no instruction channel. A slower, more
  dignified academic read is written into the script -- shorter sentences, a
  comma exactly where the breath should fall.
- A paragraph of cues is spoken as one take and cut back into cue files by its
  own transcript, so the pacing across a scene belongs to one narrator. The same
  transcript proves every line: a cue whose numbers are not in the audio stops
  the run. Write formulas as spoken Chinese in the cue's `say` (mathspeech does
  the LaTeX for you) -- the model cannot read LaTeX.

### 3.5 Render and composite

```bash
vs render --project <dir>
vs mix    --project <dir>
vs qc     --project <dir>          # includes the F3 optical-centering gate
vs layoutcheck --project <dir>     # run F3 alone: which label sits how many pixels off center in which box
```

---

## 4. Composition (academic-specific)

- Formulas **horizontally centered**, vertical y ∈ [380, 560]
- **≥ 140px** of clearance between formula and subtitle
- Single-line formula 120–180px tall; multi-line stacks line by line, line spacing = line height × 1.25
- Title/section labels at y ∈ [140, 220], font size 56–72
- Figure captions at y ∈ [860, 900], font size 28–34

**Forbidden**: tilted formulas, rotated formulas, 3D perspective. The gravity of academic content comes from its regularity.

---

## 5. Diagrams (non-formula illustration)

- Hand-write SVG, or use the `vslib` primitives (`panel`, `arrow`, `Cam`)
- Complex diagrams go through `core/canvas.py` (SVG → Edge rasterization)
- Diagram colors must obey the semantic colors of `aesthetics/color.md`
- Axes/grid at alpha ≤ 60

---

## 6. Terminology and symbol consistency

1. One concept, one symbol throughout the film (never `x` up front and `ξ` later).
2. Bold vectors — `\bm{v}` or `\mathbf{v}`; **never** arrows (print convention).
3. Sets as `\mathbb{R}`, operators as `\operatorname{tr}`.
4. Units as `\,\mathrm{m/s}` (`\,` is the thin space).
5. A symbol's meaning must be annotated on screen at its first occurrence.

---

## 7. Correctness verification (gate 8)

The four things you must do:
1. **Every formula compiles** (zero errors from `latex -halt-on-error`)
2. **Numeric spot-checks**: verify every equation carrying numbers in Python to 1e-9
3. **Symbol consistency scan**: grep the formulas of the whole film, confirm the symbol of one physical quantity never changes
4. **Every number on screen must be computed**: any value shown on screen has to come
   out of the same dict/array guarded by an `assert`; never type one in by hand.
   Hand-typed numbers drift, and formatted numbers lie.

```bash
python -c "
import numpy as np
from scipy import integrate
print(integrate.quad(lambda x: np.exp(-x*x), -np.inf, np.inf))
"
```

How rule 4 is written (measured on no-free-lunch: the conclusion card hand-typed
「其余 0.5」 ("the rest: 0.5"), while the enumerated `ERR_PAR` puts majority vote at **0.75**;
the bar tops then printed it as **0.8** through `f"{e:.1f}"`.
One number appears three times in the film with three values — the viewer believes it once and is wrong):

```python
ERR_PAR = {name: float(np.mean(guess[mask] != truth[mask])) ...}   # the single source of truth
assert ERR_PAR["跟奇偶"] == 0.0

def fmt(v):                     # exact decimal: 0.75 must never become 0.8
    s = f"{v:.2f}".rstrip("0")
    return s + "0" if s.endswith(".") else s

for d in (ERR, ERR_PAR, ERR_SPARSE):
    assert all(float(fmt(v)) == v for v in d.values())   # formatting does not lie

ROWS = [("奇偶为偶的 8 种", f"跟奇偶 {fmt(ERR_PAR['跟奇偶'])}，"
         f"其余最低 {fmt(min(PAR_OTHERS))}", GREEN)]      # the copy is assembled from the data
```

The same holds for the **numbers in the narration** (`narration.srt`): they must agree
with these values and be edited together with the data — do not leave a line saying
「还停在 0.5」 ("it is still at 0.5") to contradict the 0.75 on screen.

---

## 8. Common failure modes

| Failure | Fix |
|---|---|
| Formula drawn with PIL | Switch to `latex.render_png` |
| Formula image stretched | Re-render at the target px, dpi≥600 |
| Chinese formula fails to compile | Use dvisvgm + xelatex, or move the variables to Latin script |
| Formulas too dense to read | Split frames, 1 headline formula per frame |
| Formula fights the subtitle | Guarantee ≥140px clearance |
| Terminology inconsistent front to back | Build a glossary, verify it with grep |
| TTS cannot read a formula | Write the Chinese reading into the script |
| Screen number disagrees with the asserted value | Take every value from the asserted dict; print it exactly with `fmt()` |
| The picture answers narration not yet spoken | Split scenes per cue; a scene covers only its own cues |
| A hand-drawn rectangle never reports overflow | `content_bboxes()` only knows registered boxes: every rectangle needs `_rec(box)` |
