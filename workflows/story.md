# Production line D · Story picture book (the agent draws it itself)

> Core: **the agent paints on an SVG canvas**. Not hunting assets to collage, not calling a stock library.
> Pipeline (verified): hand-written SVG → headless Edge rasterization (perfect Chinese) → Ken-Burns camera → scene frames.

---

## 0. When to take this line

- Narrative, fable, children's story, literature, scene reenactment, historical scenes, case recreation
- Decision key: **there is a plot / characters / a timeline / an emotional arc**

If it is pure knowledge exposition → take **E Knowledge explainer**.

---

## 1. Dependencies and verification

```bash
vs doctor --workflow story
```

Required (verified on this machine):
- Headless Edge ✅ (`msedge --headless=new --screenshot`, perfect Chinese rendering)
- `core/canvas.py` ✅ (SVG assembly + Ken-Burns)
- ffmpeg ✅ / TTS ✅

---

## 2. Painting principles

### 2.1 Fix the style first, never change it

Before starting, write the **single** style definition into `brief.md`:

```
Style: flat geometry + limited palette (5 colours)
Line: no strokes (pure colour blocks)
Shape: circles / organic curves, no right angles
Character: minimal silhouette, no facial detail
Texture: none
```

**It must hold for the whole film.** Changing style mid-way = the whole film is scrap.

### 2.2 Colour blocks, not outlines

- Subjects are **pure colour blocks** (no outlines)
- The silhouette reads from value contrast, not from a stroke line
- Where separation is needed, add a 2px dark "inner stroke" (one step darker in the same hue family); never a black line

### 2.3 Limited palette

**≤ 6 colours** (background included). Example:
```
Background  #f7f5f0
Primary     #2b5f9e   subject / characters
Accent      #c0503c   emotional focus
Mid         #e8d5a8   ground / large masses
Shadow      #1a1d21   shade / night
Sprig       #7fa87f   plants / life
```
The semantic colours of `aesthetics/color.md` may be relaxed on this line (a story needs mood colour), but **one colour, one emotion** still holds.

### 2.4 Characters

- Minimal build: head (circle) + body (trapezoid/ellipse) + limbs (thick round-capped lines)
- **No facial detail** (at most two dots for eyes). A full face reads as cheap and slides easily into the uncanny valley.
- Express emotion through **posture and proportion** (leaning forward = tension, opened up = ease)
- Head-to-body ratio: head : full height = 1 : 5 (children's style) or 1 : 7 (realistic style), uniform across the film

### 2.5 Scenes

- Every scene has **3 layers**: far (large colour masses) → mid (the subject) → near (foreground occluder)
- Value difference between layers ≥ 25% (see `aesthetics/composition.md` §5)
- Desaturate the background and drop its contrast to pull depth

---

## 3. Production process

### 3.1 Story structure

```
Act 1  Setup (10–15% of runtime)  who, where, what state
Act 2  Conflict (50–60%)          something goes wrong, attempts, failure
Act 3  Turn (15–20%)              the key discovery / choice
Act 4  Ending (10–15%)            the new state + aftertaste
```

When writing `script.md`, mark each act's **emotional goal** (what the viewer should feel at that moment).

### 3.2 Storyboard

Each row of `storyboard.md`:
| # | Time | Voiceover | Shot description (for the painting) | Camera | Emotion |

**The shot description must be concrete enough to paint**:
- ❌ "a person in a forest"
- ✅ "mid ground, a silhouette figure in a brick-red coat standing on the right third line, behind it five rows of dark-green triangular firs at decreasing value, a warm beige ground block owning the lower 1/3, a warm-yellow glow r=180 alpha=40 above the figure's head"

### 3.3 The shot table (shots.json, the single source of truth)

One shot = one SVG + one camera move. The top level of `shots.json`:

```json
{
  "palette": "paper",
  "line": "story",
  "fps": 30, "w": 1920, "h": 1080,
  "shots": [
    {
      "id": "opening", "svg": "scenes/opening.svg", "dur": 9.0,
      "fade_in": 0.6,
      "camera": { "keys": [[0, 0.42, 0.46, 1.00], [9.0, 0.50, 0.44, 1.10]],
                  "ease": "cubic_in_out" },
      "breath": 0.006, "breath_period": 7.0,
      "vignette": 0.20, "vignette_warm": true,
      "grain": 0.009
    }
  ]
}
```

- **`palette` / `line` are mandatory**: they become the scene module's `PALETTE_NAME` / `SUB_LINE` and decide
  which ink the subtitles use. Omit them and the project is treated as midnight — white text on paper (measured 1.31:1, utterly unreadable).
- `camera.keys` are `[t, cx, cy, zoom]` keyframes (normalized coordinates); `ease` takes any curve name
  from `motion.py`; the old two-frame `from`/`to` form is still supported.
- `breath` keeps a "shot that has already stopped" alive: a still frame longer than 3 seconds reads as a render that froze.
- `grain` on paper must not exceed 0.010: grain is already weighted by lightness, but bright frames still pay for it
  mostly (measured on the same frame: 0.016 uniformly weighted = 18.8 Mbps).
- Transitions: `cross_in` + `transition` (`dissolve`/`fade_black`/`wipe`/…).

### 3.4 Rasterization and preview

```bash
python core/canvas.py raster --project samples/<slug>
python core/canvas.py render --project samples/<slug> --shot opening --t 4.5 --png work/f.png
```
Under the hood it is Edge: `msedge --headless=new --disable-gpu --screenshot=<out.png>
--window-size=1920,1080 <in.svg>`, with the studio fonts injected into it.
Since `msedge.exe` is only a launcher that hands the command line to an already-running browser and returns in ~0.0 s, `rasterize()` waits for the output file to appear and stop growing, and resolves every path it passes to the browser to an absolute one (a relative `--screenshot` target is resolved by the *browser's* working directory).
**Verified**: Chinese renders perfectly, no tofu boxes.

SVG requirements:
- `viewBox="0 0 1920 1080"`
- Chinese: `font-family="Noto Serif SC"` (titles) / `"Noto Sans SC"` (body)
- Gradients use `<linearGradient>`/`<radialGradient>`, value difference between the two stops ≤ 6 (`aesthetics/color.md` §2)
- **Never** soften large areas with the Gaussian blur of a `<filter>` (rasterization is slow and dirty)

### 3.5 The scene module

The story line's `scene.py` only exposes the canvas project in the contract shape:

```python
import canvas
_proj = canvas.CanvasProject(HERE, scale=2)
_mod = canvas.as_module(_proj)
SCENE_ORDER, SCENE_DURATIONS, SCENE_FUNCS = _mod["SCENE_ORDER"], _mod["SCENE_DURATIONS"], _mod["SCENE_FUNCS"]
PALETTE_NAME, SUB_LINE = _mod["PALETTE_NAME"], _mod["SUB_LINE"]
```

After that it is exactly like the other lines: `vs render --module samples/<slug>/scene.py ... --line story`.

### 3.6 Camera and rhythm

- Ken-Burns rate ≤ 0.04 scale/s (see `aesthetics/motion.md` §4)
- Between scenes: hard cut (80%) / cross dissolve 0.3–0.5s (within one space) / fade to black 0.4s (chapter break)
- **Forbidden**: flips, zoom blur, particle transitions

### 3.7 Voiceover

- `vs tts --style story` is a label only: Vox has **no** rate/loudness/pitch knob
  or instruction channel -- that rule is owned by academic.md §3.4 (the old
  +8/+10/+5 were cloud Doubao parameters, and that route is retired). A read
  that should be "a little faster and warmer than the academic line" is written
  into the script -- short sentences, a comma exactly where the breath belongs.
- Switch mouths with `--voice` / `VOICE=`, and only among the **four donor clips**
  `vs voices` lists: this machine's Vox clones a timbre from a reference clip and
  takes no speaker id. A film may carry more than one voice (dialogue), but every
  cue must then pass `vs voicesim`, which measures per cue whether it is still the
  same person.
- Leave **1.5 s of silence** at an emotional beat -- let the picture speak.
- A number has to be *heard*: the block is cut by its own transcript and each
  line's numbers are compared against it. This donor has eaten digits (3.42 came
  out as 3.2), so a line that cannot be cleared is re-spoken alone, and if it
  still fails the run stops rather than mixing a wrong figure.

---

## 4. Composition (story specific)

- The subject occupies **30%–50%** of the frame, **off-center** (rule of thirds, x ∈ {640, 1280})
- Every frame keeps **≥1 flat colour mass** (sky / ground / wall)
- Value difference between subject and background ≥ 30%
- Lead room along the gaze (whichever side the character looks to, give that side 20% more space)

---

## 5. Common failure modes

| Failure | Fix |
|---|---|
| Art style drifts mid-film | Lock the style definition before starting |
| Characters with faces look wrong | Remove the face, express through posture |
| Too many colours | Cut to ≤6 colours |
| Outlines drawing the silhouette | Switch to pure colour blocks + value contrast |
| Detail everywhere | Keep ≥1 flat colour mass |
| Ken-Burns too fast | ≤0.04 scale/s |
| Silence with no emotion | Leave 1.5s at the key beats |
| Shot description too abstract | Write it down to "paintable" granularity |
