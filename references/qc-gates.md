# Gates: what is checked, what a failure means

A gate is a program that exits non-zero. Nothing in this pipeline is "checked
by eye and assumed fine"; if a claim matters, some script computes it.

## Gate A — syntax, import, contract

| check | failure means | action |
|-------|---------------|--------|
| `py_compile` | the module has a syntax error | fix it; nothing else can run |
| `import` | top-level code raised: missing font, missing data file, numpy error | read the traceback; the frame path is never reached |
| `FRAME_W/FRAME_H` | wrong canvas | must equal the engine's output frame (1920x1080 x `VS_RENDER_SCALE`); take them from vslib, never hardcode |
| `SCENE_ORDER` vs `SCENE_DURATIONS` | a scene has no duration, or a duration has no scene | align them |
| a scene under 0.5 s | a typo in the table | fix the number |

## Gate B — frames, safe area, glyphs

- Every scene is rendered at 10%, 50% and 90% of its duration. A crash at 90%
  is common when the last beat has an off-by-one.
- Safe area. Two different rules, because two different things are drawn:
  - a module that exposes `content_bboxes` (its own **text**, in design pixels)
    is hard-gated on both edges: bottom `≤ 820`, top `≥ 64`. A title whose ink
    starts above 64 is cut by the frame, and a push-in only lowers it further.
  - otherwise the picture *is* scenery (a storybook page, a screen recording),
    which may legitimately reach into the caption strip. There the gate measures
    what actually matters: the contrast the subtitle gets on that frame
    (`enforce_subtitle_contrast`, ≥ 4.5:1 after any ink/plate swap), and it
    reports how many scenery pixels sit in the band. The old absolute-brightness
    census (`L > 96`) was replaced: on a cream page it called all 460800 pixels
    of the band "content" while missing the real intrusion.
- Glyphs: the union of `TEXT_INVENTORY`, every non-ASCII string literal in the
  module, and the SRT is checked against the three font faces. One uncovered
  character fails the gate.

  Measured failure: Avenir Next has no arrows, no `∈`, no `∩` — drawing a
  string containing them produced tofu. `FontBook` now splits each string into
  runs by cmap coverage and draws each run with the first face that has the
  glyph (Arial Unicode as the fallback); this audit checks the union of all
  strings. Superscript Unicode (`⁻¹`, `ⁿ`) exists only in the fallback face and
  sits slightly off next to its neighbours — write `x^-1` in body text.
- `storyboard.jpg` is written for human review: one row per scene, the
  subtitle band tinted red.

Drawing failures these frame checks exist to catch (relocated from
pitfalls.md; each number is what the check measured, not an impression):

- **Position-blending a straight band into a horseshoe folds it onto
  itself.** At the halfway point both legs sit on the same line and the fill
  turns into a mangled polygon. → Interpolate the *bend angle* instead: a
  straight leg, an arc of angle φ, a tangent leg. φ = 0 gives the straight
  band, φ = π the horseshoe, and the strip never self-intersects.
- **Longitudinal grid lines drawn as chords cut across a bent band.** A line
  from `f(0, k)` to `f(1, k)` is a straight chord through the bend. → Sample
  60 points along the band. Cross-sections may stay straight: the normal is
  constant along them.
- **A `min_h` clamp applied to a flipped interval makes every strip 1 px.**
  PIL raises "y1 must be greater than or equal to y0" for a negative height,
  and a `if h < min_h` guard written on a signed difference always fires when
  the sign is negative, so every strip silently became a hairline. →
  Normalise with `min`/`max` before clamping.
- **The itinerary prefix is built from the *last* symbol inward.** The set of
  points whose itinerary starts `(s1, s2)` is `S_s1(S_s2([0,1]))`, not
  `S_s2(S_s1([0,1]))` — the nested rectangles looked correct and pointed at
  the wrong place; the assertion in `selftest()` caught it (`[1,0,0,...]` vs
  `[1,1,1,...]`).

## Gate F3 — optical centring (preflight, `core/layoutcheck.py`)

A label centred on its em box sits high inside the pill, card or panel drawn
around it, by about 0.35 x its own size, in both Chinese and Latin. The eye
rejects the frame either way, so this is a gate and not a note: `vs qc` runs it
as "F3. optical centring" on every project.

```
python core/layoutcheck.py --project <dir> --times 0.5,3,7 --tol 1.5 [--json out.json]
vs layoutcheck --project .                       # same thing through the launcher
```

| what it does | why it is shaped that way |
|-------|---------------|
| loads the scene module the way `render.py` does | it sees the geometry the scene actually computes, not a reimplementation of the scene's layout maths |
| records every container box and every label placement, then pairs each centred label with the tightest container that holds it | a panel is a region, not a container; the snugness test keeps the report about containers |
| exits 1 when an ink centre is more than `--tol` (default 1.5) design px from its container centre | `--json` writes the failing `{scene, label, dx, dy}` list |

It judges only the axes the anchor asked to centre: a label anchored `lm` in a
wide panel is left-aligned by design, and measuring its horizontal centre
against that panel would invent a failure. A label that sits on the artwork
itself has no box to be centred in; it prints as `----` and is not a failure.
It measures geometry rather than pixels, so it runs at any render scale and
needs no encoded frame. The fix for a failure is always the same:
`text_sprite` + `hug` + `blit` (`references/code-contract.md` §2.5 keeps the
API; the rationale lives here).

Measured failure: centring a text sprite centres its em box, not its glyphs.
A sprite sized from font metrics (`height = size * 1.75`, drawn at anchor
`"lt"`) and then centred in a pill, card or panel leaves the visible ink
sitting high — the glyphs never fill the em box. `work/audit/ink_audit.py` on
this studio's own faces: 9 of 9 text-in-container call sites sat 12.5–44.5
design px off centre, and the offset is approximately 0.35 × the font size,
in Chinese as well as in Latin. That is what the author saw and rejected
("字都没在框里居中"); it is a measurement, not a taste question. A hand-rolled
text sprite (`Image.new` + `textbbox` + `paste`) re-imports both defects: it
hands you an em-box rectangle to centre, and once the raster has been blurred,
faded or rescaled nothing downstream can recover where the letters are.
`vslib.text_sprite` crops to the ink plus a transparent `bleed` (so blur/
wipe/fade have room) and carries `.ink`, `.ink_w`, `.ink_h`, `.advance`,
`.label`; `.with_img()` / `.scaled()` / `.tint()` preserve that geometry
through an effect pass. This gate fails any label off by more than 1.5
design px.

## Gate S — subtitle budget (preflight, `core/subgate.py`)

`aesthetics/subtitle.md` carried 22 characters a line, 12 characters a second and
81% of the frame width as prose. Measured against the guidelines the audience's
idea of "professional subtitles" comes from, that budget lets a cue sit ~37%
longer and ~33% faster on screen; nothing in the pipeline read the numbers, so
they drifted on every project. Gate S is those numbers as a program: it exits 1,
it runs in preflight as "S. subtitle budget", and it counts violations *per rule*
because "which rule does the library break most" is the question that decides
what gets rewritten first.

```
python core/subgate.py --project <dir> [--video FILE | --frames-dir DIR] [--json out.json]
bin/vs subgate --project <dir>                         # launcher: sets the project's scale first
```

| what it reads | why that input |
|---|---|
| `work/narration_cues.json` if present, else `narration_cues.json` | the scheduled file's `onset/tail/speech/real_end` were measured off the audio; the script file is the author's guess and the run says which it used |
| `voice/meta.json` | `duration` is the measured length of the spoken line and `text` is the display string — the rate rule divides characters by *audio seconds*, not by the window the script asked for |
| `spec.json` | frame size (must be a whole multiple of the 1920x1080 design space) and `scenes` for the cue→scene mapping |
| `config.json` `subtitle` | the geometry the renderer will actually use, so the gate measures the shipped wrap rather than a second implementation of it |

The on-screen window is computed exactly as `render.load_subs` computes it
(speech span plus its 0.30 s hold), and the line break is the one
`vslib.wrap_text`/`_wrap_math` produce, so a PASS here means the shipped frame,
not a re-derived ideal one. `$...$` spans are stripped before counting
characters — they are typeset, not read letter by letter — and the count of
stripped spans is printed.

The thresholds and their sources are owned by `aesthetics/subtitle.md` — §2
for duration and reading speed, §1.7 for the three hard pixel lines — and are
deliberately **not** re-tabulated here; changing a number means defeating the
source cited there first. The gate verdicts, by name:

- text-only rules (no frames needed): `lines` (≤ 2 per cue), `chars/line`,
  `width`, `rate`, `dwell` (≥ 0.6 s; prose ≤ 7.0 s, cards containing formulas
  ≤ 9.0 s), `gap` (≥ 0.4 s between adjacent cues, or fully continuous), 
  `bounds` (first cue ≥ 0.0 s; no cue outlives its measured speech + the
  0.30 s linger), `scene` (no cue straddles a cut: the boundary must sit in a
  legal gap).
- pixel rules (need `--video`/`--frames-dir`): `px:height` (line ink
  5.5%–6.6% of frame height, 8.0% when the cue contains `$...$`), `px:region`,
  `px:seam`, `px:contrast`, `px:found`.

Measured failure behind the wrapping rule: the legacy mixer wrapped by
character, so "horseshoe" became "horsesho" + "e". → Wrap by word for Latin
script, by character for CJK; the per-line caps (16 CJK / 37 Latin) are
enforced by `vslib.wrap_text` itself, not only by this gate.

Without `--video`/`--frames-dir` the run says so and skips the pixel rules;
with them, it samples inside each cue window and measures the caption ink
really on screen (the ink, not the em box), the ground behind the glyphs as
the **p95** local luma inside the glyph boxes, and the worst frame of the cue
rather than the average one — the band-mean the engine used before is the bug
class where a bright object crosses behind one word and the mean still passes.

In preflight, gate S is **fatal when `voice/meta.json` exists** (the audio is
measured, so the budget is real) and **a warning when it does not** — before the
first TTS pass there is no spoken length to divide by, and a script window is not
evidence. The per-rule tally is printed at the end of every run:

```
8 cues checked
   chars/line     7 cue(s)  (88%)
   width          4 cue(s)  (50%)
   gap            3 cue(s)  (38%)
   most-broken rule: chars/line
```

## Gate N — narration coverage (`core/textgate.py`)

The gate exists to catch a frame that presents a claim the viewer cannot read
off the screen without the voice — off-screen mathematics, and conclusions
stated ahead of their cue.  It is **not** a coverage requirement: the honest
way to satisfy it is to delete off-spine sentences from the frame in the first
place — a film is not obliged to typeset everything, and what is not on the
spine should not be on the canvas either.  Padding a cue, or writing a cue that
merely restates what the frame shows, to make this gate go quiet is the defect;
it must never be the fix.  The gate samples every scene
on a 1 s grid, records when each string is actually pasted onto the frame, and
compares that against the cue windows (the measured
`work/narration_cues.json` when it exists, the written `.srt` otherwise):

| verdict | meaning |
|---|---|
| `unnarrated claim` | no cue in the whole film shares a token with this sentence — **fails** |
| `ahead of their cue` | shown more than `LEAD` (1.5 s) before the earliest cue that could explain it — reported, never fails |
| `no text sampled` | the gate is blind to this scene's placement path — **not** a pass |
| exit 2 | nothing at all was sampled, so there is no evidence either way |

Only *sentences* are judged: a string counts as a claim when it carries a CJK
sentence mark (`，。：；、！？`) or ≥8 CJK characters — ASCII `.` and `,` are
deliberately excluded, or "除过 0.9" becomes a claim.  Citations (`et al.`,
arXiv, NeurIPS, a DOI) are exempt, and so is a scene's own nameplate (`title` /
`display` role, or anything up in its first 0.6 s), which is allowed to lead the
voice.  Measured before those exemptions: 24 of 30 "orphans" on no-free-lunch +
pvalue-meaning + attention-heads were axis ticks, table cells and legend chips.

Why the ordering half does not fail: it depends on 2-gram overlap, and a diagram
caption whose wording differs from the narration ("这一行给这一列的权重" vs the
cue "行是提问的那个词") shares a single token and then matches whatever later
cue happens to reuse that word.  On attention-heads that produced a false
"premature" on a film whose ordering is fine, so it prints as `!` and a human
decides.

Where a typeset string is deliberately un-narrated — a table cell, a nameplate,
a citation, a formula the eye is meant to read in silence — register it in the
scene module's `UNNARRATED` list, the engine's own sanctioned exemption
mechanism (`core/preflight.py`):
`UNNARRATED = ["全 0 是 0.2，全 1 是 0.8"]`.  The exemption is
per-string and reviewable; the gate itself is never loosened.

Known blind spot (measured): the story line bakes its lettering into the SVG
canvas, so `paper-boat` samples nothing and exits 2.  The gate is honest about
that instead of passing it.

## Gate C — voice

One engine and one call path (the local VoxCPM2 worker through
`tts-stack/vox_client`), so the failure modes are the worker's, not a cloud
account's:

| error | meaning |
|-------|---------|
| `not starting the worker: X GiB free ... needs ~7 GiB` | the GPU is shared with other live windows; the client refuses instead of being squeezed into a silent death. Stop the other job. |
| `worker not ready within 120s (last health: ...)` | the ~25 s model load never reported ready; check `vs voices --status` and the worker log |
| `/say failed (400): unknown voice ... {"voices": [...]}` | a name that is not one of the four donor clips (`vs voices`) |
| `/say gave no answer within Ns and nothing was written to ...` | the take needed more than its budget. It is **not** re-sent: the worker is single-threaded, so a second request would pay for the paragraph twice. Raise the budget or shorten the block. |
| `server claimed X but no file is there` | the worker answered with a path it did not write |
| `line(s) failed the accuracy screen` | the transcript does not match the script, or a number the script says is not in the audio |

The accuracy screen is a gate, not a report: a failing line is re-spoken alone,
and if it still fails the run stops.  There is no cloud key to fall back to and
the transcript environment (`.venv-asr`) is required — voicing is blocked rather
than shipped unheard.

Re-takes: the worker returns best-of-N by the campplus ruler (4 for the xiaohe
donors, 2 for lingxurou); the studio additionally re-requests a block **once** when
the read lands outside its pace band (measured rtf 2.7-3.5 per take, so a 12 s
paragraph costs 60-90 s of GPU — this retry is not free, and pace errors of 0.00
are the normal outcome, not the exception).

## Gate D — audio bounds

A cue with no run of 40 ms above −38 dBFS is silent or corrupt. That is a
failure, not a warning: the scheduler has no onset to align to, and the cue
would be placed by metadata, which is exactly the bug this pipeline exists to
avoid.

Leading silence > 1 s is a warning: it usually means the sentence begins with a
symbol the synthesiser read as a pause.

Measured failure: **TTS metadata lies.** Doubao's `lead_in` was off by up to
0.84 s on sentences beginning with a formula token, and two sentences
overlapped in the delivered file. → Onset/tail are measured from the decoded
waveform (`bounds.py`), never from the response JSON. The full lesson — the
transcript-based cut, the boundary bookkeeping — lives in
`references/voice.md`; this is its pointer.

Related measured failure: **a scene whose picture finishes early freezes for
seconds.** With hand-guessed beat times the animation ran 8.8 s ahead of the
voice by the end of a 7-sentence scene, and the last 9 s were a still frame.
→ `retime.py` re-spaces the beats from the measured speech, and the animation
reads its beat table from `spec.json`, so re-timing cannot desynchronise the
code.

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

`gate.json` records the verdict, the errors, the warnings and the scene table.
CI-style use: `jq -e .pass work/gate.json`.

Measured failure: **`GAP` is a floor, not a target.** Setting it to 0.3 s "to
sound snappier" produced overlapping subtitles, because the subtitle window is
`[start - pad, tail + pad]` and two adjacent windows met in the middle. Check 8
is the floor that prevents it.

### The vacuous check that this version fixes

The legacy engine contained

```python
need = max(observation_end[scene], scene_durations[scene])
if scene_durations[scene] < need: fail(...)
```

which can never fire, because the left side is one of the terms of the max. It
looked like a coverage check and checked nothing. Version 2.0 compares the
scene duration against the observation window *and* against every cue's
speech end separately.

## Gate F — render

- ffmpeg exit code per scene.
- After concat, `|measured − timeline| ≤ 1 frame × scenes + 0.05 s`. A larger
  drift means a scene was rendered at a stale duration (the usual cause: a
  `timing.py` from a previous run). Concatenating scenes of different lengths
  silently drifts — each segment keeps the old duration and the total is off
  by seconds — so `--resume` refuses a segment whose duration differs by more
  than a frame.
- No libass, no drawtext: the local ffmpeg build has neither. Subtitles must
  be transparent PNGs composited with `overlay enable='between(t,a,b)'`.
  Asking for `-vf subtitles=` fails at the last step, after the whole render.

## Gate G — mix

The usual failures are a filter graph with too many inputs (split the pass) and
an `adelay` larger than the track (check `start − onset ≥ 0`). Both print the
ffmpeg stderr tail.

Two probing traps measured on this machine's ffmpeg:

- **A malformed lavfi probe kills the process silently.** `doctor.py`
  originally passed a labelled filter *graph* to `-f lavfi -i`, which is not a
  filter chain; the process died with exit 137 and printed nothing, because
  stdout was buffered. → Probe each filter with a valid single chain, flush
  prints, and put a timeout on every subprocess.
- **`amix` with one input is not a valid probe.** It needs at least two;
  probing it with one either fails or hangs. Use two `sine` sources.

## Gate H — delivery audit

| check | threshold |
|-------|-----------|
| resolution | exactly the declared `frame` (default: the engine's, 3840x2160) |
| fps | at or above the 30 floor, and the declared value |
| audio stream | present, AAC |
| mean level | > −30 dB |
| final 2 s | peak > −40 dB (the last line was not cut) |
| gaps | no silence ≥ 1.2 s inside the narration |

A silent tail is the single most common real defect: it means the last cue's
`real_end` exceeded the scene's duration and the video was cut before the
voice finished.

## Two laws of process (relocated from pitfalls.md)

- **Render only after the gates are green.** Rendering before the gate is
  green wastes 5–10 minutes per attempt and hides the real error. The pipeline
  scripts exit non-zero for a reason; do not `|| true` them.
- **Never `rm` the work directory.** Move it to the trash after the user
  confirms the delivered file. A re-render with the TTS cache gone costs real
  money.

## What is deliberately *not* checked

- Aesthetic quality. The storyboard is for the human. Optical centring and the
  subtitle budget are the two exceptions that became measurable: they are Gate F3
  and Gate S, not taste.
- Lip-sync style frame accuracy of subtitles; ±1 frame is irrelevant here.
- Pixel-perfect colour. Consistency is enforced by using one palette module.
