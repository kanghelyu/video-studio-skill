# Gates: what is checked, what a failure means

A gate is a program that exits non-zero. Nothing in this pipeline is "checked by eye and assumed fine"; if
a claim matters, some script computes it.

## Gate A — syntax, import, contract

| check | failure means | action |
|-------|---------------|--------|
| `py_compile` | the module has a syntax error | fix it; nothing else can run |
| `import` | top-level code raised: missing font, missing data file, numpy error | read the traceback; the frame path is never reached |
| `FRAME_W/FRAME_H` | wrong canvas | must equal the engine's output frame (1920x1080 x `VS_RENDER_SCALE`); take them from vslib, never hardcode |
| `SCENE_ORDER` vs `SCENE_DURATIONS` | a scene has no duration, or a duration has no scene | align them |
| a scene under 0.5 s | a typo in the table | fix the number |

## Gate B — frames, safe area, glyphs

- Every scene is rendered at 10%, 50% and 90% of its duration. A crash at 90% is common when the
  last beat has an off-by-one.
- Safe area. Two rules, because two things are drawn: a module that exposes `content_bboxes`
  (its own **text**, in design pixels) is hard-gated on both edges — bottom `≤ 820`, top `≥ 64`; otherwise
  the picture *is* scenery and may reach into the caption strip, and the gate measures instead the contrast
  the subtitle gets on that frame (`enforce_subtitle_contrast`, ≥ 4.5:1 after any ink/plate swap) and
  reports how many scenery pixels sit in the band.
- Glyphs: the union of `TEXT_INVENTORY`, every non-ASCII string literal in the module, and the
  SRT is checked against the three font faces; one uncovered character fails. Measured: Avenir Next lacks
  arrows, `∈`, `∩`, so `FontBook` draws each string in runs by cmap coverage with the first face that has
  the glyph; superscript Unicode (`⁻¹`) lives only in the fallback — write `x^-1` in body text.
- `storyboard.jpg` is written for human review: one row per scene, the subtitle band tinted red.

Drawing failures these frame checks exist to catch (relocated from pitfalls.md; each number is what the
check measured): a straight band position-blended into a horseshoe folds onto itself → interpolate the
*bend angle* φ (0 = straight band, π = horseshoe); chords cut across a bent band → sample 60 points along
the band; a `min_h` clamp on a flipped interval makes every strip 1 px → normalise `min`/`max` before
clamping; the itinerary prefix nests the *last* symbol inward, `S_s1(S_s2([0,1]))` not `S_s2(S_s1([0,1]))`
— caught by the `selftest()` assertion.

## Gate F3 — optical centring (preflight, `core/layoutcheck.py`)

A label centred on its em box sits high inside its container (measured, in Chinese and Latin alike —
`references/code-contract.md` §2.5, `../rsi/lessons.md` 2026-10-21/22); the eye rejects the frame either
way, so this is a gate and not a note, and `vs qc` runs it as "F3. optical centring" on every project.
Mechanically: it loads the scene module the way `render.py` does, pairs each centred label with the
tightest container that holds it, and exits 1 when an ink centre is more than `--tol` (default 1.5) design
px from its container centre (`--json` writes the failing `{scene, label, dx, dy}` list). It judges only
the axes the anchor asked to centre; a label on the artwork itself prints `----`, not a failure; it
measures geometry rather than pixels, so it runs at any render scale. The fix is always `text_sprite` +
`hug` + `blit` (`references/code-contract.md` §2.5).

```
python core/layoutcheck.py --project <dir> --times 0.5,3,7 --tol 1.5 [--json out.json]
vs layoutcheck --project .                       # same thing through the launcher
```

## Gate S — subtitle budget (preflight, `core/subgate.py`)

The budget as a program: exits 1, runs in preflight as "S. subtitle budget", counts violations *per rule*,
and prints the tally (cues checked, violations per rule, most-broken rule — what gets rewritten first).

```
python core/subgate.py --project <dir> [--video FILE | --frames-dir DIR] [--json out.json]
bin/vs subgate --project <dir>                         # launcher: sets the project's scale first
```

Reads `work/narration_cues.json` (else `narration_cues.json`), `voice/meta.json` — `rate` divides
characters by the *measured audio seconds* in it, not by the window the script asked for — `spec.json`,
and `config.json` `subtitle`. The on-screen window is computed exactly as `render.load_subs` computes it
(speech span plus its 0.30 s hold) and the break is the one `vslib.wrap_text`/`_wrap_math` produce, so a
PASS means the shipped frame; `$...$` spans are stripped before counting (they are typeset, not read).

Verdicts, text-only rules: `lines` (≤ 2 per cue), `chars/line`, `width`, `rate`, `dwell` (≥ 0.6 s; prose ≤
7.0 s, cards containing formulas ≤ 9.0 s), `gap` (≥ 0.4 s between adjacent cues, or fully continuous),
`bounds` (first cue ≥ 0.0 s; no cue outlives its measured speech + the 0.30 s linger), `scene` (no cue
straddles a cut: the boundary must sit in a legal gap).

Verdicts, pixel rules (need `--video`/`--frames-dir`; without them the run says so and skips them):
`px:height` (line ink 5.5%–6.6% of frame height, 8.0% when the cue contains `$...$`), `px:region`,
`px:seam`, `px:contrast`, `px:found`. With frames it samples inside each cue window and measures the
caption ink really on screen (the ink, not the em box) over the **p95** local luma of the ground behind
the glyphs, taking the worst frame of the cue, not the average (a band-mean hides a bright object crossing
one word).

The thresholds and their sources are owned by `aesthetics/design.md` §Subtitles and are deliberately
**not** re-tabulated here. In preflight, gate S is **fatal when `voice/meta.json` exists** (the audio is
measured, so the budget is real) and **a warning when it does not** — before the first TTS pass there is
no spoken length to divide by; a script window is not evidence.

Measured lesson behind the wrapping rule: the legacy mixer wrapped by character ("horseshoe" became
"horsesho" + "e") → wrap by word for Latin script, by character for CJK; the per-line caps (16 CJK / 37
Latin) are enforced by `vslib.wrap_text` itself.

## Gate N — narration coverage (`core/textgate.py`)

The gate catches a frame that presents a claim the viewer cannot read off the screen without the voice. It
is **not** a coverage requirement: the honest fix is to delete off-spine sentences from the frame in the
first place — padding a cue, or writing one that merely restates what the frame shows, is the defect,
never the fix. It samples every scene on a 1 s grid, records when each string is pasted, and compares that
against the cue windows (measured `work/narration_cues.json` when it exists, the written `.srt`
otherwise):

| verdict | meaning |
|---|---|
| `unnarrated claim` | no cue in the whole film shares a token with this sentence — **fails** |
| `ahead of their cue` | shown more than `LEAD` (1.5 s) before the earliest cue that could explain it — reported, never fails |
| `no text sampled` | the gate is blind to this scene's placement path — **not** a pass |
| exit 2 | nothing at all was sampled, so there is no evidence either way |

Only *sentences* are judged: a string counts as a claim when it carries a CJK sentence mark (`，。：；、！？`) or
≥8 CJK characters — ASCII `.` and `,` are deliberately excluded, or "除过 0.9" becomes a claim. Citations
(`et al.`, arXiv, a DOI) are exempt, and so is a scene's own nameplate (`title`/`display` role, or
anything up in its first 0.6 s), which is allowed to lead the voice — measured before those exemptions,
the orphans were axis ticks, table cells and legend chips (`../rsi/lessons.md`, 2026-10-21). The ordering
half never fails: it depends on 2-gram overlap and produced a false `premature` on a film whose ordering
was fine, so it prints `!` and a human decides.

A deliberately un-narrated string (table cell, nameplate, citation, a formula read in silence) goes in the
scene module's `UNNARRATED` list — the engine's sanctioned exemption (`core/preflight.py`): `UNNARRATED = ["全 0 是 0.2，全 1 是 0.8"]`. Per-string and
reviewable; the gate itself is never loosened.

Known blind spot (measured): the story line bakes its lettering into the SVG canvas, so `paper-boat` samples nothing and exits 2 — the gate is honest about that, not passing.

## Gate C — voice

One engine and one call path (the local VoxCPM2 worker through `tts-stack/vox_client`), so the failure
modes are the worker's, not a cloud account's:

| error | meaning |
|-------|---------|
| `not starting the worker: X GiB free ... needs ~7 GiB` | the GPU is shared with other live windows; the client refuses instead of being squeezed into a silent death. Stop the other job. |
| `worker not ready within 120s (last health: ...)` | the model load never reported ready; check `vs voices --status` and the worker log |
| `/say failed (400): unknown voice ... {"voices": [...]}` | a name that is not one of the four donor clips (`vs voices`) |
| `/say gave no answer within Ns and nothing was written to ...` | the take needed more than its budget. It is **not** re-sent: the worker is single-threaded, so a second request would pay for the paragraph twice. Raise the budget or shorten the block. |
| `server claimed X but no file is there` | the worker answered with a path it did not write |
| `line(s) failed the accuracy screen` | the transcript does not match the script, or a number the script says is not in the audio |

The accuracy screen is a gate, not a report: a failing line is re-spoken alone, and if it still fails the
run stops. There is no cloud key to fall back to and the transcript environment (`.venv-asr`) is required
— voicing is blocked rather than shipped unheard. Re-takes: the worker returns best-of-N by the campplus
ruler (4 for the xiaohe donors, 2 for lingxurou); the studio additionally re-requests a block **once**
when the read lands outside its pace band.

## Gate D — audio bounds

A cue with no run of 40 ms above −38 dBFS is silent or corrupt. That is a failure, not a warning: the
scheduler has no onset to align to, and the cue would be placed by metadata. Leading silence > 1 s is a
warning: the sentence usually begins with a symbol the synthesiser read as a pause.

Measured failure: **TTS metadata lies** — `lead_in` off by up to 0.84 s on sentences beginning with a
formula token, two sentences overlapped → onset and tail are measured from the decoded waveform
(`bounds.py`), never from the response JSON; the full lesson lives in `references/voice.md`. Related: a
scene whose picture finishes early freezes → `retime.py` re-spaces the beats from the measured speech,
and the animation reads its beat table from `spec.json`, so re-timing cannot desynchronise the code.

## Gate E — timeline

Ten checks, in this order:

1. `spec.scenes` keys equal `spec.scene_order`
2. cue indices are exactly `1..N` in scene order
3. `LAG`, `GAP`, `HOLD`, `SUB_PAD` inside their allowed ranges
4. every cue has an `event`; `event ≤ observation_end` of its scene
5. every cue has measured bounds
6. `start ≥ event + LAG`
7. a cue's speech does not spill past its scene's end
8. adjacent real-speech gap ≥ `GAP`
9. subtitle windows do not overlap
10. each scene's duration ≥ its observation window

`gate.json` records the verdict, the errors, the warnings and the scene table. CI-style use: `jq -e .pass
work/gate.json`.

Measured failure: **`GAP` is a floor, not a target** — setting it to 0.3 s "to sound snappier" made two
adjacent subtitle windows meet in the middle; check 8 is the floor that prevents it (`../rsi/lessons.md`,
2026-10-21).

### The vacuous check that this version fixes

The legacy engine contained

```python
need = max(observation_end[scene], scene_durations[scene])
if scene_durations[scene] < need: fail(...)
```

which can never fire, because the left side is one of the terms of the max. It looked like a coverage
check and checked nothing. Version 2.0 compares the scene duration against the observation window *and*
against every cue's speech end separately.

## Gate F — render

- ffmpeg exit code per scene.
- After concat, `|measured − timeline| ≤ 1 frame × scenes + 0.05 s`. A larger drift means a
  scene was rendered at a stale duration (the usual cause: a `timing.py` from a previous run). `--resume`
  refuses a segment whose duration differs by more than a frame.
- No libass, no drawtext: the local ffmpeg build has neither. Subtitles must be transparent PNGs
  composited with `overlay enable='between(t,a,b)'`; `-vf subtitles=` fails at the last step, after the
  whole render.

## Gate G — mix

The usual failures are a filter graph with too many inputs (split the pass) and an `adelay` larger than
the track (check `start − onset ≥ 0`). Both print the ffmpeg stderr tail. Probing traps measured on this
machine's ffmpeg: a malformed lavfi probe kills the process silently, exit 137, nothing printed → probe
each filter with a valid single chain, flush prints, timeout on every subprocess; and `amix` with one
input is not a valid probe → use two `sine` sources.

## Gate H — delivery audit

| check | threshold |
|-------|-----------|
| resolution | exactly the declared `frame` (default: the engine's, 3840x2160) |
| fps | at or above the 30 floor, and the declared value |
| audio stream | present, AAC |
| mean level | > −30 dB |
| final 2 s | peak > −40 dB (the last line was not cut) |
| gaps | no silence ≥ 1.2 s inside the narration |

A silent tail — the last cue's `real_end` exceeded the scene's duration and the video was cut before the
voice finished — is the single most common real defect.

## Two laws of process (relocated from pitfalls.md)

- **Render only after the gates are green** — rendering first wastes 5–10 minutes per attempt
  and hides the real error; never `|| true` the pipeline scripts.
- **Never `rm` the work directory** — trash it only after the user confirms delivery; a re-render
  with the TTS cache gone costs real money.

## What is deliberately *not* checked

- Aesthetic quality — the storyboard is for the human; optical centring and the subtitle budget
  are the two exceptions that became measurable (Gates F3 and S, not taste).
- Lip-sync style frame accuracy of subtitles; ±1 frame is irrelevant here.
- Pixel-perfect colour; consistency is enforced by using one palette module.
