---
name: video-studio
description: >-
  Local video studio: turns a one-sentence request into a delivered film. Six
  production lines -- mathematical derivation animation (3b1b grade, every formula
  really compiled from LaTeX), academic/paper explainers, software demos (real
  screen recordings with camera pushes), story/picture-book (the agent draws its own
  SVG canvas plus Ken-Burns moves), general science explainers and product films
  (real footage, minimal type, voice carries the claim). Carries the genre grammar
  (pacing, the narration standard, text budget per genre), the typography system, caption
  craft, local VoxCPM2 voiceover with transcript proof, BGM ducking, quality gates,
  delivery and the RSI loop. Triggers: 做个视频, 动画, 讲解视频, 公式动画, 数学动画,
  软件演示, 录屏, 故事动画, 绘本动画, 科普视频, 产品视频, 宣传片, 字幕, 配音, 成片,
  渲染, 剪辑, 加 BGM, 学术视频; make a video, animation, explainer, product film,
  voiceover, captions, render, deliver.
metadata:
  agent_created: true
  version: 3.3.0
  surface: pointer
---

# Video Studio -- a map, not a manual

The implementation lives in the workspace; every local agent shares one copy.
Changing the engine means changing the workspace, and the next render picks it up.
This file holds only what you need **before** you read anything else: where things
are, what order to do them in, and the laws that cost an incident.

## 0. Read this skill by map, never by dump

You are expected to load ~2-4 documents per job, not the whole tree. Loading
everything is how an agent reads nothing: the constraint you needed ends up at
line 900 of a file you skimmed.

| when | read | budget |
|---|---|---|
| always | this file | ~300 lines |
| after routing | `workflows/<line>.md` -- the procedure for that line | 120-240 |
| before writing any script | `references/genre-grammar.md` -- the narration standard, length, text budget, structure per genre | ~200 |
| before touching how frames look | `aesthetics/design.md` (typography, colour, subtitles, composition, motion) | ~380 |
| when the job has voice | `references/voice.md` | ~96 |
| when a step fails or a number looks off | `references/qc-gates.md` (gates + measured failures), `references/standards.md` | on demand |
| when writing scene code | `references/code-contract.md` (API), `references/pipeline.md` (steps) | on demand |

Hard rule: **at most two `references/` files per job** unless a gate fails. If you
find yourself needing a third, the job is two jobs -- finish the first. Total
reading budget for one film: ~700 lines. If your plan requires more, you are
reading to feel safe instead of reading to decide.

## 1. Resolve the workspace root

First directory containing `bin/vs`, call it `VS`:

1. `$VS_ROOT`
2. `~/.workbuddy/video-studio`          <-- the default location on this box
3. `~/Documents/video-studio`

None exists: stop, tell the user "the workspace is missing". Never rebuild the
engine from memory, never start a second implementation. Paths below are relative
to `VS`.

## 2. Order of work (no step may be skipped)

```
$VS/bin/vs doctor --workflow <line>        # environment gate; fix the box first
$VS/bin/vs route "<the user's own words>"  # let the router pick the line
read $VS/workflows/<line>.md               # that line's procedure
read $VS/references/genre-grammar.md       # what this genre owes its audience
cp $VS/templates/build.py <project>/work/  # the slot/hold/density builder; do not hand-roll it
```

When the router's answer contradicts what the user asked for, the user wins -- say
why, never switch lines silently. Lines: `math-animation`, `academic`,
`software-demo`, `story`, `explainer`, `product` (see `workflows/router.md`).

## 3. Laws that hold in every genre

These are not style advice. Each one is the residue of a rejected film.

- **The screen carries the object; the voice carries the meaning.** Whatever the
  cue is about is *on the canvas* before or as the cue starts. The voice says what
  it does, not what it says: "the multiplier crosses minus one here, so the
  two-cycle splits" -- never "lambda two equals four plus two mu minus mu squared".
  Reading a formula aloud spends the resource the viewer needs for the idea and
  leaves the eye idle. Speak a number only when the claim turns on it (0.16 versus
  -1.25), and say what it means in the same breath.
- **One frame, one object.** Every frame shows exactly the thing currently being
  explained, and the information richness lives in the *sequence*, not in the
  frame. Dense stills (six annotations at once early) are how a film feels busy and
  says nothing. If it is on screen, the current sentence needs it.
- **Silence is the exception, not the rhythm.** The default is cues back-to-back
  at the engine's gap floor and a scene tail of ~0.5 s -- the model the original
  engine shipped with. Grant a hold (`[[hold 2.4]]` reserves 2.4 s with no cue
  and no beat) only where the eye has work: a construction being drawn, a
  formula worth reading, a result landing -- and keep it short. Low-information
  moments get none: after the attribution, after the reference card, at
  transitions, the next cue starts straight away. There is no density quota and
  no per-hold length to hit (`references/genre-grammar.md` owns the narration
  standard); the two failures are a podcast playing over pictures, and its
  mirror image -- a film that stops to breathe where there is nothing to look at.
- **Never buy silence by simplifying the domain animation.** The cure for "too
  fast" is less talk (and, rarely, a hold where the eye has work) -- never fewer
  steps, never a static frame in place of a construction. In a math film the
  derivation is still fully drawn; in a product film the product is still really
  shown working. Cutting the craft to make room for the voice is the failure
  this studio was built to fix.
- **Motion has weight, in every line.** `motion.Track` with non-linear easing,
  staggered entrances, camera moves (`V.Cam`) where the line allows it. Linear
  movement and whole-block fades are forbidden. No static stretch over 6 s inside a
  scene: something must move, grow or be pointed at. Transitions are baked into the
  head of a scene and **must not change its length**.
- **Formulas are compiled, never drawn.** LaTeX through dvipng/dvisvgm; no ASCII
  art, no LaTeX source pasted as text; multi-colour via `xcolor` matched to the
  palette. **No Han inside a formula** -- use
  `vslib.formula_line("area scaled by $|\\det A|$")`, words to FontBook, maths to
  TeX (`latex.py` refuses and says so).
- **One cue, one idea (one formula at most).** A `narration.srt` line is caption
  and script at once. A four-term series read aloud runs 14.5 s and bursts the
  dwell ceiling. Draw the equation; narrate what it does; if it must be spoken,
  give it its own cue.
- **The caption budget is measured, not adjectived.** `vs subgate --project X
  [--video final.mp4]`: <=16 Han or 37 Latin per line, <=2 lines, width <=68% of
  frame, dwell 0.6-7 s, <=9 Han chars/s, a card may not outlive its own speech;
  ink 5.5-6.6% of frame height (8.0% with a formula), safe area, plate seam, WCAG
  contrast >=4.5:1 on p95 luminance in the glyph box. `! subtitle swapped` at
  render means the scene never declared `PALETTE_NAME` -- declare it.
- **Type goes through the role system** (`vslib.ROLE_FACES`), never
  `ImageFont.truetype`. Captions use `prose`; `body` is for dense annotation only;
  `msyh`/`simsun` appearing as a workhorse means a font is missing -- install it.
  `vs layoutcheck` requires every label (formula lines counted individually) to ink
  >=2.0% of frame height.
- **A film may not strobe, and may not blink.** `vs flash final.mp4` runs the WCAG
  2.3.1 / ITU-R BT.1702 rule and reports blinks separately. Dissolve for
  continuity; a dip to black is an editorial beat and needs >=1.2 s. The two
  blinking films in the corpus both used `fade_black` between two bright shots of
  one scene.
- **Native 4K, 30 fps floor.** `VS_RENDER_SCALE=2`, 3840x2160; scene code writes
  design pixels only (1920x1080) and draws with `vslib.draw(layer)`, never
  `ImageDraw.Draw(layer)` (that pastes 1080p into a 4K corner). Screen recordings
  do not fake it: they deliver what the display captured.
- **Translucency has one spelling.** The canvas is RGB; `fill=(r,g,b,a)` is drawn
  solid (engine refuses it). Pre-mix with `vslib.over()` or composite an RGBA layer
  with `blit`. Sixteen "fades" in two accepted films never faded.
- **Every number on screen is computed.** Same dict or array an `assert` checks,
  formatted with `fmt()`, cited identically by narration and summary card.
- **A frame that failed is not kept.** Delete rejected frames, sample stills and
  debug images on the spot; scratch goes to `$VS/work/`; run
  `$VS/bin/vs prune` before finishing. The next agent globs `samples/` for
  references -- a `debug_iso.png` sorting before `final.mp4` becomes the standard.
- **Before delivery, three things**: `vs qc`; look at real extracted frames
  yourself; listen to the voice (first and last cue minimum). Contact sheet =
  composition and rhythm; centring, type size and contrast are **measured on real
  frames**. A 1916px thumbnail made one session read a dark plate as a light one.
- **Series work reuses the shared tooling (standing order, 2026-10-24).** A
  multi-episode series (e.g. `samples/dynsys-01..09`) keeps its narration brief,
  refit/audit/mirror scripts and the series plan in `samples/_shared/` and each
  project's `work/`.  Read `samples/_shared/dynsys_brief.md` before writing any
  narration for the series; retime with `refit_episode.py`, verify with
  `audit_episodes.py`, mirror the English edition with `sync_en_edition.py` --
  do not reimplement them per session.
- **Every film opens with the brand intro (standing order, 2026-10-24).** `vs
  deliver` prepends `assets/brand/andy_intro_4k.mp4` by default: six seconds,
  handwritten "Andy" (Allura) written on along the glyph skeleton over near-black,
  silent, fades up 0.6 s and back down 1.6 s; the film answers with its own 1.6 s
  fade-up (`mix --fade-in`, on by default -- so the intro-to-film cut is a 1.6 s
  dip through black, never a pop). `--no-intro` exists but needs the owner's
  explicit say-so; a different intro is `--intro <file>`. The intro is rebuilt by
  `assets/brand/render_intro.py` (font + masters live beside it) -- never hand-edit
  the masters, rerender instead. `videogate` exempts the first 2 s from its
  black-frame rule for exactly this reason.

### The timing model (engine truth, `core/timeline.py`)

```
start     = max(event + LAG, previous real tail + GAP)
scene_end = max(observation_end, last real tail + HOLD)
subtitle  = [start - SUB_PAD, real_tail + SUB_PAD]
```

| param | default | allowed | meaning |
|---|---|---|---|
| `LAG` | 0.30 | 0.20-0.80 | voice lags its animation beat |
| `GAP` | 0.60 | >= 0.60 | hard anti-collision gap between sentences -- the default rhythm is back-to-back |
| `HOLD` | 0.50 | 0.40-0.80 | silence after the last word of a scene |
| `SUB_PAD` | 0.25 | 0.10-0.60 | subtitle lingers after the last word |

`event` and `observation_end` are local to their scene and live in `spec.json`,
not in the code, so the film can be re-timed without touching the drawing.
Voice bounds are **measured**, not declared: `bounds.py` decodes each take and
finds the first/last 10 ms frame above -38 dBFS sustained 40 ms.

## 4. The six lines and what each one owes

Full table with evidence in `references/genre-grammar.md`; the procedure per line
is the workflow doc. Speech density is deliberately *not* a column here: it is a
diagnostic `work/build.py` prints afterwards, never a target a draft is written to
(the numbers that used to sit in this column are what produced caption-track
narration with dead tails). What decides whether a draft is usable is whether a
viewer of the frame can follow the step and knows what was concluded.

| line | length | voice | text on screen | motion floor |
|---|---|---|---|---|
| math-animation | 8-20 min/ep | only why each step is legal; stops while the construction moves | formula + one annotation | full derivation, camera pushes, constructed motion |
| academic | 10-25 min | the paper's own structure supplies the pauses | one claim + one figure | figure builds, zoom to the part under discussion |
| software-demo | 3-10 min | most speech of any line -- the eye is already on the pointer | keybinding / one label | live capture + deliberate camera push |
| story | 3-8 min | least of any line -- the page must not be duplicated | one short line at a time | Ken-Burns, page turns, parallax |
| explainer | 5-12 min | one concept at a time, named once | one concept per scene | drawn diagram, reveal by stage |
| product | 15-60 s | the only text channel, so the busiest | product name + one claim | real product footage, motion follows use |

Two numbers behind the teaching rows (evidence and the full per-genre tables
live in `references/genre-grammar.md`, which owns the narration standard): MOOC
engagement peaks at ~6 min, so a 40-min lecture must be *chaptered* into 6-10
min arcs; and Khan-style hand-construction holds attention roughly 1.5-2x a
talking slide. Product films: show the product inside the first 2 s.

## 5. RSI: every finished job leaves the skill stronger

```
$VS/bin/vs rsi record --project <slug> --workflow <line> \
      --axes '{"clarity":88,"typography":90,"motion":85,"audio":87}' \
      --defects "caption unreadable on the paper palette; band luminance 232 / contrast 1.31:1"
$VS/bin/vs rsi lesson "no white captions on a light plate: the palette is measured, not declared" --source <slug>
$VS/bin/vs rsi snapshot --tag v3.3 --note "what changed"
$VS/bin/vs rsi report
```

A defect needs **reproducible evidence** (frame, command, pixel, duration); a fix
lands in the engine or in a doc (not a comment); versions go through
`rsi/ledger.json`. `record`/`lesson`/`snapshot`/`report` are real `rsi/engine.py`
commands -- check `--help`, do not invent flags. Method: Google Dream-RSI, RRSI
(`references/rsi-log.md`).

## 6. Environment (verified; do not re-probe)

| item | value |
|---|---|
| Python | `~/.workbuddy/binaries/python/envs/default/Scripts/python.exe` (Pillow/numpy/fontTools; no torch) |
| ffmpeg | 9.x under the WinGet Links directory (gdigrab available) |
| TeX | TeX Live 2026 (latex/xelatex/dvipng/dvisvgm) |
| SVG raster | headless Edge (`--headless=new --screenshot`); `resvg` if on PATH |
| Voice | VoxCPM2 worker in `~/Documents/tts-stack` via `127.0.0.1:8078`; ASR in `.venv-asr` |
| Fonts | `$VS/fonts/` (SmileySans, Ma Shan Zheng, LXGW WenKai, Source Han Serif/Sans VF, Playfair, Source Serif 4, Fraunces, Inter, JetBrains Mono) |

One GPU is shared with other live windows: tts needs **7 GiB free** and refuses
below that rather than being silently killed. Check `vs voices --status` before
promising audio; if the card is busy, do every silent step first and voice in a
later pass (cached takes make re-voicing cheap). Voiceover details, the four
voices, block-cut rules and the transcript gate live in `references/voice.md`.

## 7. Self-check and the shortest path

```
$VS/bin/vs doctor --all
python $VS/core/test_motion.py      && python $VS/core/test_mathspeech.py
python $VS/core/test_typography.py  && python $VS/core/test_voicing.py
python $VS/core/test_canvas.py      && python $VS/core/test_flashcheck.py
python $VS/core/test_dynlib.py
$VS/bin/vs prune                     # sample dirs hold accepted work only
```

Run these after an engine change, before touching any project. A project's
`vslib.py` is a **live link**; if it carries an old snapshot, delete
`vslib.py`/`latex.py`/`motion.py` and re-run `vs new` or `scaffold.link_engine()`.

```
vs route "the request" -> the line
vs new slug --workflow <line>   # scene.py / spec.json / narration.srt / run_pipeline.sh
write narration.srt -> spec.json -> scene.py
cd <project> && ./run_pipeline.sh   # every step is a gate; first failure stops the run
```

`run_pipeline.sh` runs doctor -> preflight -> layoutcheck -> tts -> say ->
voicesim -> bounds -> retime -> timeline -> render -> framesheet/typesheet/
motionsheet (**look at them**) -> mix (fades the film up from black) -> qc ->
videogate -> flash -> deliver (splices the brand intro). Every step is a gate;
first failure stops the run.
