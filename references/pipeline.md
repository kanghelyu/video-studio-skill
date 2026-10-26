# The complete chain for one film (Pipeline)

> The **only** authoritative procedure. Every command below is real `bin/vs` arguments -- copy it and it runs. A command that does not run is a documentation defect: log a lesson through RSI.

Working-directory convention: every project lives in `samples/<slug>/`, every intermediate in `samples/<slug>/work/`. Only source code and an accepted deliverable may sit at the root of `samples/<slug>/` (see `core/prune.py`).

**`--project` comes first.** `vs` looks for its inputs through the real layout (`work/timing.py`, `voice/meta.json`, `video_silent.mp4`, `work/subs`) and continues only when it finds them; when it does not, it prints `x <what> does not exist: <candidate list>` and exits 2. Hand-write `--timing/--meta/--video/...` only to override the default layout.

## 0. Environment

```bash
$VS/bin/vs doctor --line <math|academic|demo|story|explainer|product>
$VS/bin/vs doctor --all
```

`doctor` checks ffmpeg (gdigrab), TeX Live, the Edge rasteriser, the voice stack (the worker's state, each donor clip and its transcript, the ASR that screens it), and whether **each role's primary face is really in `fonts/`** -- a missing font prints WARN "falling back to the system face, put the font in fonts/", and that is a warning to act on, not a hint.

## 1. New project

```bash
$VS/bin/vs new <slug> --workflow <line> --title "..." --duration 60s --audience "..."
```

Produces `scene.py` / `narration.srt` / `spec.json` / `brief.md` / `README.md` / `run_pipeline.sh`, plus the three **live links** `vslib.py` `latex.py` `motion.py`. Never copy-paste the engine into a project (see `references/code-contract.md`).

## 2. Write the content (the one step that needs a human/agent to think)

Write the narration first, then match the pictures to it:

```bash
$VS/bin/vs plan --project samples/<slug> --script script.md   # derive durations and shot count back from the script
python samples/<slug>/scene.py --frame <scene> <t> --png work/f.png   # single-frame preview
```

Chinese narration runs at ≈ **4.6 characters/second**: settle the duration first and then squeeze content into it, and it is always too tight. The module contract (`SCENE_ORDER` / `SCENE_DURATIONS` / `SCENE_FUNCS` / `render_scene(name, t)` / `TEXT_INVENTORY`, plus the mandatory `PALETTE_NAME` and `SUB_LINE`) is in `references/code-contract.md`.

## 3. Static gates (spend 0.1 s before paying for a voice)

```bash
$VS/bin/vs qc --project samples/<slug>          # a scene.py present means preflight
$VS/bin/vs layoutcheck --project samples/<slug> --times 0.5,3,7 --tol 1.5
```

Gate order and meanings: `references/qc-gates.md`. `layoutcheck` hangs off the F3 gate of `vs qc`; run it alone to get "which label sits how many pixels off centre in which box" directly.

## 4. Voiceover

```bash
$VS/bin/vs tts --project samples/<slug> --style <math|academic|story|demo|explainer>
$VS/bin/vs say --project samples/<slug>         # proof-read every spoken line
$VS/bin/vs voicesim --project samples/<slug>    # is the whole film still one person?
```

- One engine, one call path: the resident VoxCPM2 worker through `tts-stack/vox_client` (failure modes: `references/qc-gates.md` Gate C). `--style` is a **label** -- Vox takes no rate/loudness/pitch and no instruction sentence, so delivery is written into the script. `vs voices` lists the four donor clips; a Chinese donor reading English is refused.
- Audio and the manifest land in `voice/`: `cue_NN.wav` (48 kHz) + `voice/meta.json` (a **list of records**: `index/audio/duration/voice/block/boundary/screen/...`). A project's own `meta.json` is a dict and the gates reject it by shape.
- The caption shows the original text; the voice reads the mathspeech-normalised version.
- Proof-reading each line is not a ritual: the breath comma in a short clause, and whether `\hat` reads as "hat" or "estimate", only show up when spoken.
- A paragraph of cues is spoken as one take and cut into cue files by its own transcript; every line's numbers are then compared with that transcript -- nothing reaches the mix that says a different figure from the one on screen (Gate C).
- Caching is content-hashed (text + voice + donor + style), so only a changed line is re-paid.

## 5. Bounds and re-timing

```bash
$VS/bin/vs bounds --meta samples/<slug>/voice/meta.json --out work/bounds.json
$VS/bin/vs retime --spec spec.json --meta voice/meta.json --bounds work/bounds.json
```

`bounds` measures the real `onset` (first audible syllable) and `tail` (just before the trailing silence) of every clip, and `retime` derives the beats back from them (add `--dry-run` to look without touching anything). Skip this step and the animation finishes before the audience hears it.

## 6. Timeline

```bash
$VS/bin/vs timeline --project samples/<slug>
```

Two-clock scheduling: the picture clock and the voice clock run separately, and `events` and `observation_ends` in `spec.json` are both **times relative to their own scene** (written as absolute time the gate rejects outright). LAG / GAP / HOLD / SUB_PAD semantics are owned by the live law document `skill/video-studio/SKILL.md`. Emits `work/timing.py` (`TOTAL` / `SCENE_DURATIONS` / `NARRATION_CUES`) and `work/narration_cues.json`; it carries its own gate, and only `PREFLIGHT PASS total=…` counts as passing.

**Change `spec.json` and this step must be re-run**: `timing.py` is generated, a hand edit gets overwritten, and without a re-run the render still uses the old durations.

## 7. Render

```bash
$VS/bin/vs render --project samples/<slug> --line <line> --resume \
      --cues work/narration_cues.json
```

- Subtitles are burned into the picture here (`--no-subs` leaves it to mix; the screen-recording line uses that).
- Transitions are declared in `SCENE_TRANSITIONS` in `timing.py` and **baked into the head of the scene**, so the scene duration stays put and audio and picture cannot drift.
- The frame is measured once before each caption is burned: under 4.5:1 contrast it prints `! <scene>: subtitle swapped` -- go back and declare `PALETTE_NAME`.
- `--only a,b` re-renders only the changed scenes (**but it skips the concat**, so after the change run `--resume` once without `--only` to concatenate `video_silent.mp4`).

## 8. Look at it yourself (not skippable)

```bash
$VS/bin/vs framesheet --module samples/<slug>/scene.py --timing work/timing.py \
      --subs work/narration_cues.json --line <line> --out work/qc/frames.png
$VS/bin/vs typesheet --out work/qc/type.png
$VS/bin/vs motionsheet --out work/qc/motion.png
```

Open these three images and **look at them**. A render that succeeded is not a picture that works -- every genuine defect this project has found was found here.

## 9. Mix

```bash
$VS/bin/vs mix --project samples/<slug> --line <line> --no-subs --out final.mp4
```

Voice chain: 80Hz high-pass → compression → **two-pass linear EBU R128** (default −18 LUFS; a single-pass loudnorm is a time-varying gain, so it pumps) → BGM ducks under the subtitles → AAC. With no BGM named, the theme follows the production line (math/academic/demo → 数学科普, story → 情绪陪伴, explainer → 日常小确幸), and inside one theme the least-used track wins. With `--no-subs` there is no need for `--subs-dir` (otherwise mix refuses, to avoid double subtitles).

## 10. The two finished-film gates and delivery

```bash
$VS/bin/vs qc --project samples/<slug>                  # the scene-module gate
$VS/bin/vs videogate --video final.mp4 --srt narration.srt --work work/qc/video
$VS/bin/vs flash final.mp4                              # WCAG 2.3.1 / BT.1702 flash gate on the finished file
$VS/bin/vs deliver --video final.mp4 --out ~/Desktop/<name>.mp4 --report work/delivery.md
```

`videogate` reads **the file the audience actually gets** (the screen-recording line has no scene.py, so this is the only way to gate it):

| gate | what it measures | why |
|---|---|---|
| V1 container | a video stream **and** an audio stream, 16:9, not below the declared `frame`, frame rate ≥30, bitrate scaled with the pixel count | a mix that dropped a track, or a resolution downgrade part-way through, shows up here |
| V2 the narration fits | the last subtitle + 0.3s ≤ the file duration | a cut-off sentence is the hardest defect to notice yourself |
| V3 loudness | the `ebur128` Summary: I / LRA / true peak | measuring the voice alone is not a loudness lock |
| V4 the picture is alive | the sampled frames are not all black, the subtitle band is not identical frame by frame | a stuck screen recording / a still frame posing as a finished film |
| V5 subtitles really there | the subtitle band must differ between different cues | mix forgot to burn the subtitles |

`flash` runs the WCAG 2.3.1 / ITU-R BT.1702 strobe rule on the finished file and reports blinks separately; a film may not strobe and may not blink (measured reasons: `references/standards.md` §1–2). The scene-module E gate branches by production line (`references/qc-gates.md` Gate B).

## Resolution and frame rate (design space vs output space)

The design space is always 1920x1080; the output space is design × `VS_RENDER_SCALE` (default 2 → 3840x2160):

```bash
vs new <slug> --line math --scale 2 --fps 30     # writes the spec into spec.json
VS_RENDER_SCALE=1 vs render --project ...        # briefly back to 1080p (A/B or first aid)
```

`frame` / `fps` in the project's `spec.json` are the **authoritative declaration**; the frame-rate floor is **30** (`vslib.MIN_FPS`), refused below, not warned. The bitrate cap scales with the pixel count (`render.rate_cap`). Scene code never scales itself -- `vslib.draw(layer)` and `content_bboxes()` semantics are in `references/code-contract.md` §0. **The screen-recording line does not fake 4K**: it delivers the size the display was really captured at, and the push-in crops in the original pixels.

## Measured wall-clock on this machine (CPU software rendering)

| step | rate |
|---|---|
| render 1080p | 4–5 fps (a 64s film takes about 6.3 minutes) |
| render 4K | simple scene ~32 fps wall clock; a heavy scene (formula sprites + grain + polygons) is about 4 times slower by pixel count |
| voiceover | one block (2-4 cues, ~12 s of speech) = 60-90 s of GPU at best-of-4, plus ~25 s once for the worker load; a cached run costs seconds |
| videogate (20 frame extractions + ebur128) | 8–15s |
| one film (16–64s) | about 8–12 minutes end to end |

## One command

`vs studio --project samples/<slug>` is the one-shot chain -- tts → render → mix → qc → deliver in a single command (pass `--keep-going` to continue past a failed step). Use it when nothing needs a human in the middle; use the step-by-step sequence above when it does.

`run_pipeline.sh` in the project directory is the whole 3→10 sequence above, and every step of it is a gate: any step that exits non-zero stops the chain. It uses exactly the `--project` form documented on this page.
