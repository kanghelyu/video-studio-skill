# The complete chain for one film (Pipeline)

> This is the **only** authoritative procedure. Every command below is real `bin/vs`
> arguments -- copy it and it runs. A command that does not run is a documentation defect:
> log a lesson through RSI.

Working-directory convention: every project lives in `samples/<slug>/`, every intermediate in
`samples/<slug>/work/`. Only source code and an accepted deliverable may sit at the root of
`samples/<slug>/` (see `core/prune.py`).

**`--project` comes first.** `vs` looks for its inputs through the real layout
(`work/timing.py`, `voice/meta.json`, `video_silent.mp4`, `work/subs`) and continues only
when it finds them; when it does not, it prints `x <what> does not exist: <candidate list>`
and exits 2 -- it no longer feeds a placeholder such as `Path("NONE")` downstream, and it no
longer leaves you guessing from half a traceback. Hand-write `--timing/--meta/--video/...`
only to override the default layout.

---

## 0. Environment

```bash
$VS/bin/vs doctor --line <math|academic|demo|story|explainer|product>
$VS/bin/vs doctor --all
```

`doctor` checks: ffmpeg (gdigrab), TeX Live, the Edge rasteriser, the voice stack
(the worker's state, each donor clip and its transcript, the ASR that screens it),
and whether **each role's primary face is really in `fonts/`** -- a missing font
prints WARN "falling back to the system face, put the font in fonts/", and that is
a warning to act on, not a hint.

## 1. New project

```bash
$VS/bin/vs new <slug> --workflow <line> --title "..." --duration 60s --audience "..."
```

Produces `scene.py` / `narration.srt` / `spec.json` / `brief.md` / `README.md` /
`run_pipeline.sh`, plus the three **live links** `vslib.py` `latex.py` `motion.py`: they load
the workspace engine first and fall back to `_frozen_*.py` only when the engine is gone.
Never copy-paste the engine into a project again -- copy it once and that project is still on
the old engine after the engine gets fixed (both the typography and the animation rewrites
tripped on this).

## 2. Write the content (the one step that needs a human/agent to think)

Write the narration first, then match the pictures to it:

```bash
$VS/bin/vs plan --project samples/<slug> --script script.md   # derive durations and shot count back from the script
python samples/<slug>/scene.py --frame <scene> <t> --png work/f.png   # single-frame preview
```

Chinese narration runs at ≈ **4.6 characters/second**. Settle the duration first and then
squeeze content into it, and it is always too tight.

The contract is in `references/code-contract.md`: `SCENE_ORDER` / `SCENE_DURATIONS` /
`SCENE_FUNCS` / `render_scene(name, t)` / `TEXT_INVENTORY`, plus `PALETTE_NAME` and
`SUB_LINE` (**must be declared**: the subtitle ink and plate are picked from them, undeclared
the film is silently treated as midnight).

## 3. Static gates (spend 0.1 s before paying for a voice)

```bash
$VS/bin/vs qc --project samples/<slug>          # a scene.py present means preflight
$VS/bin/vs layoutcheck --project samples/<slug> --times 0.5,3,7 --tol 1.5
```

A syntax → B import → C contract → D a real render of every scene at 10%/50%/90% → E safe
area → F glyph coverage → F2 formulas really compile → **F3 labels really centred on the
ink** → G storyboard. Details in §10 and `references/qc-gates.md`.

`layoutcheck` already hangs off the F3 gate of `vs qc`; you run it alone because it answers
"which label sits how many pixels off centre in which box" directly, which is faster than
reading the storyboard. Fixing a new scene against it is the cheapest way to work (standing
in the project directory it is `vs layoutcheck --project .`).

## 4. Voiceover

```bash
$VS/bin/vs tts --project samples/<slug> --style <math|academic|story|demo|explainer>
$VS/bin/vs say --project samples/<slug>         # proof-read every spoken line
$VS/bin/vs voicesim --project samples/<slug>    # is the whole film still one person?
```

- One engine, one call path: the resident VoxCPM2 worker, through
  `tts-stack/vox_client`. `--style` is a **label** -- Vox takes no
  rate/loudness/pitch and no instruction sentence, so delivery is written into the
  script. `vs voices` lists the four donor clips; the donor's own script is the
  language, and a Chinese donor reading English is refused.
- Audio and the manifest land in `voice/`: `cue_NN.wav` (48 kHz) +
  `voice/meta.json` (a **list of records**: `index/audio/duration/voice/block/
  boundary/screen/...`). A project's own `meta.json` is a dict and the gates reject
  it by shape.
- The caption shows the original text; the voice reads the mathspeech-normalised
  version (`$e^{i\pi}+1=0$` becomes "e to the i pi, plus one, equals zero").
- Proof-reading each line is not a ritual: the breath comma in a short clause, and
  whether `\hat` should read as "hat" or "estimate", only show up when spoken.
- A paragraph of cues is spoken as one take and cut into cue files by its own
  transcript; every line's numbers are then compared with that transcript. Nothing
  reaches the mix that says a different figure from the one on screen.
- Caching is content-hashed (text + voice + donor + style), so only a changed line
  is re-paid, and a block take already on disk is reused instead of regenerated.

## 5. Bounds and re-timing

```bash
$VS/bin/vs bounds --meta samples/<slug>/voice/meta.json --out work/bounds.json
$VS/bin/vs retime --spec spec.json --meta voice/meta.json --bounds work/bounds.json
```

`bounds` measures the real `onset` (the first audible syllable) and `tail` (just before the
trailing silence) of every clip, and `retime` derives the beats back from them (add
`--dry-run` to look without touching anything). Skip this step and the animation finishes
before the audience hears it.

## 6. Timeline

```bash
$VS/bin/vs timeline --project samples/<slug>
```

Two-clock scheduling: the picture clock and the voice clock run separately, and `events` and
`observation_ends` in `spec.json` are both **times relative to their own scene** (written as
absolute time the gate rejects them outright). Emits `work/timing.py` (`TOTAL` /
`SCENE_DURATIONS` / `NARRATION_CUES`) and `work/narration_cues.json`. It carries its own
gate: only `PREFLIGHT PASS total=…` counts as passing.

**Change `spec.json` and this step must be re-run**: `timing.py` is generated, a hand edit
gets overwritten, and without a re-run the render still uses the old durations (that is
exactly where linear-det's "the narration was 4 seconds longer than the picture" came from).

## 7. Render

```bash
$VS/bin/vs render --project samples/<slug> --line <line> --resume \
      --cues work/narration_cues.json
```

- Subtitles are burned into the picture here (`--no-subs` leaves it to mix; the
screen-recording line uses that).
- Transitions are declared in `SCENE_TRANSITIONS` in `timing.py` and **baked into the head
of the scene**, so the scene duration stays put and audio and picture cannot drift.
- The frame is measured once before each caption is burned: under 4.5:1 contrast it prints
`! <scene>: subtitle swapped`. Seeing that line means go back and declare `PALETTE_NAME`.
- `--only a,b` re-renders only the changed scenes (**but it skips the concat**, so after the
change run `--resume` once without `--only` to concatenate `video_silent.mp4`).

## 8. Look at it yourself (not skippable)

```bash
$VS/bin/vs framesheet --module samples/<slug>/scene.py --timing work/timing.py \
      --subs work/narration_cues.json --line <line> --out work/qc/frames.png
$VS/bin/vs typesheet --out work/qc/type.png
$VS/bin/vs motionsheet --out work/qc/motion.png
```

Open these three images and **look at them**. A render that succeeded is not a picture that
works -- every genuine defect this project has found (glyph fallback, grain turning into
dirt, white ink on white paper, a push-in onto an empty frame) was found here.

## 9. Mix

```bash
$VS/bin/vs mix --project samples/<slug> --line <line> --no-subs --out final.mp4
```

Voice chain: 80Hz high-pass → compression → **two-pass linear EBU R128** (default −18 LUFS; a
single-pass loudnorm is a time-varying gain, so it pumps) → BGM ducks under the subtitles →
AAC. With no BGM named, the theme follows the production line (math/academic/demo → 数学科普,
story → 情绪陪伴, explainer → 日常小确幸), and inside one theme the least-used track wins. With
`--no-subs` there is no need for `--subs-dir` (otherwise mix refuses, to avoid double
subtitles).

## 10. The two finished-film gates and delivery

```bash
$VS/bin/vs qc --project samples/<slug>                  # the scene-module gate
$VS/bin/vs videogate --video final.mp4 --srt narration.srt --work work/qc/video
$VS/bin/vs flash final.mp4                              # WCAG 2.3.1 / BT.1702 flash gate on the finished file
$VS/bin/vs deliver --video final.mp4 --out ~/Desktop/<name>.mp4 --report work/delivery.md
```

`videogate` reads **the file the audience actually gets** (the screen-recording line has no
scene.py, so this is the only way to gate it):

| gate | what it measures | why |
|---|---|---|
| V1 container | a video stream **and** an audio stream, 16:9, not below the declared `frame`, frame rate ≥30, bitrate scaled with the pixel count | a mix that dropped a track, or a resolution downgrade part-way through, shows up here |
| V2 the narration fits | the last subtitle + 0.3s ≤ the file duration | a cut-off sentence is the hardest defect to notice yourself |
| V3 loudness | the `ebur128` Summary: I / LRA / true peak | measuring the voice alone is not a loudness lock; it has to be consistent from film to film |
| V4 the picture is alive | the sampled frames are not all black, the subtitle band is not identical frame by frame | a stuck screen recording / a still frame posing as a finished film |
| V5 subtitles really there | the subtitle band must differ between different cues | mix forgot to burn the subtitles |

The E gate of `vs qc` branches by production line: a scene line that declares
`content_bboxes` is **hard-gated** (text may not press into the subtitle band); for the story
and screen-recording lines, where the picture *is* the scenery, it measures instead **whether
the subtitle is legible on it** (≥ 4.5:1 after compositing) and reports the count of picture
pixels reaching into the band as it really is.

`flash` runs the WCAG 2.3.1 / ITU-R BT.1702 strobe rule on the finished file
and reports blinks separately; a film may not strobe and may not blink (the
measured reasons live in `references/standards.md` §1–2).

## Resolution and frame rate (design space vs output space)

**The design space is always 1920x1080**: every coordinate, font size, radius and safe margin
in `scene.py` is written against it. **The output space = design space × `VS_RENDER_SCALE`**,
default 2 → **3840x2160 native 4K**.

```bash
vs new <slug> --line math --scale 2 --fps 30     # writes the spec into spec.json
VS_RENDER_SCALE=1 vs render --project ...        # briefly back to 1080p (A/B or first aid)
```

- `frame` / `fps` in the project's `spec.json` are the **authoritative declaration**; `vs`
reads them and translates them into `VS_RENDER_SCALE` / `VS_FPS` for every core tool, so the
render, the gates, the contact sheets and the finished-film gate are guaranteed to see the
same canvas size.
- The frame-rate floor is **30** (`vslib.MIN_FPS`): below it rendering is refused, not warned about.
- Whatever the engine draws itself (text, panels, formulas, subtitles, grain, vignette) is
scaled by scale automatically; scene code that wants native 4K must use `vslib.draw(layer)`
instead of `ImageDraw.Draw(layer)` and keep `content_bboxes()` returning design pixels. See
`references/code-contract.md`.
- Native is not upscaled: render one scene at scale 1 and at scale 2, then down the 4K back
to 1080p, and **95% of the pixels are identical** to the design-space render; at the same
visual size the edge transition of a native 4K glyph is about 0.1px, while blowing 1080p up
to 4K gives 2.3px (**23 times softer**).
- The bitrate cap scales with the pixel count (`render.rate_cap`): the 12M cap for 1080p
would squeeze 4K back down to 1080p sharpness, so the caps for 4K are 48M/96M; the
finished-film gate's bitrate floor is converted the same way by `w*h/1080p`.
- **The screen-recording line does not fake 4K**: it delivers the size the display was
really captured at (2940x1846 on this machine), `screenrec` no longer forces it down to
1080p, and the push-in crops in the original pixels.

## Measured wall-clock on this machine (CPU software rendering)

| step | rate |
|---|---|
| render 1080p | 4–5 fps (a 64s film takes about 6.3 minutes) |
| render 4K, simple scene | measured 32 fps wall clock (a grid + two lines of text); a heavy scene (formula sprites + grain + polygons) is about 4 times slower by pixel count |
| mix (with the two loudnorm passes) | 60–90s |
| voiceover | one block (2-4 cues, ~12 s of speech) = 60-90 s of GPU at best-of-4, plus ~25 s once for the worker load; the transcript pass that cuts and screens it is 10-30 s of CPU per film; a cached run costs seconds |
| videogate (20 frame extractions + ebur128) | 8–15s |
| one sample per line, five lines (16–64s) | about 8–12 minutes per film |

## One command

`vs studio --project samples/<slug>` is the one-shot chain -- tts → render →
mix → qc → deliver in a single command (pass `--keep-going` to continue past a
failed step). Use it when nothing needs a human in the middle; use the
step-by-step sequence above when it does.

`run_pipeline.sh` in the project directory is the whole 3→10 sequence above, and every step
of it is a gate: any step that exits non-zero stops the chain. It uses exactly the
`--project` form documented on this page, so the two chains can copy each other's commands.
