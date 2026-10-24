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
- `storyboard.jpg` is written for human review: one row per scene, the
  subtitle band tinted red.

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
`text_sprite` + `hug` + `blit` (`references/code-contract.md` §2.5).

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

| rule | threshold | source |
|---|---|---|
| `lines` | ≤ 2 per cue | BBC Subtitle Guidelines: "a maximum subtitle length of two lines is recommended" (16:9) |
| `chars/line` | ≤ 16 CJK (punctuation counted), ≤ 37 Latin | Netflix Chinese (Simplified) TTSG 16/line; BBC 37/line for broadcast Latin |
| `width` | ≤ 68% of frame width (1306 design px of 1920) | BBC online rule: 68% of a landscape 16:9 width |
| `rate` | ≤ 9 cps CJK, ≤ 17 cps Latin | Netflix TTSG (9 zh / 17 en cps); BBC 160–180 wpm is the same order |
| `dwell` | ≥ 0.6 s, ≤ 7.0 s | Netflix TTSG: 5/6 s minimum, 7 s maximum |
| `gap` | a gap must be ≥ 1.0 s (or the cues are continuous) | BBC: "this must be a minimum of one second, preferably a second and a half" |
| `bounds` | first cue ≥ 0.0 s; no cue ends after the audio total | audio total = Σ measured durations + Σ scheduled gaps |
| `scene` | a cue may not straddle a cut: the boundary must sit in a legal gap | same gap rule, at the scene boundary |

The pixel rules need frames. Without `--video`/`--frames-dir` the run says so and
skips them; with them, it samples inside each cue window and measures the
caption ink that is really on screen (the ink, not the em box), the ground behind
the glyphs as the **p95** local luma inside the glyph boxes, and the worst frame
of the cue rather than the average one — the band-mean the engine used before is
the bug class where a bright object crosses behind one word and the mean still
passes.

| rule | threshold | source |
|---|---|---|
| `px:height` | line ink 5.5%–6.5% of frame height | BBC authoring font ~1/16 of container height, line height 7–8% |
| `px:region` | ink inside the central 90% vertically and 75% horizontally | BBC 16:9 region: `origin_x ≥ 12.5%`, `origin_x+width ≤ 87.5%`, `origin_y ≥ 5%`, `origin_y+height ≤ 95%` |
| `px:seam` | the plate behind a two-line cue is ONE rectangle | BBC `fillLineGap` must be true: "no gaps between background areas of adjacent lines" |
| `px:contrast` | WCAG ≥ 4.5:1, min over the cue's visible frames | the floor subtitle.md already claims |
| `px:found` | ink present inside the card box at all | a cue window with no caption means the subtitles were never burned in |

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

The picture may not make an argument the voice never makes, and it may not make
it *before* the voice gets there.  The gate samples every scene on a 1 s grid,
records when each string is actually pasted onto the frame, and compares that
against the cue windows (the measured `work/narration_cues.json` when it exists,
the written `.srt` otherwise):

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

A scene that legitimately carries a table cell instantiating an already-narrated
claim declares it: `UNNARRATED = ["全 0 是 0.2，全 1 是 0.8"]`.  The exemption is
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
  `timing.py` from a previous run).

## Gate G — mix

The usual failures are a filter graph with too many inputs (split the pass) and
an `adelay` larger than the track (check `start − onset ≥ 0`). Both print the
ffmpeg stderr tail.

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

## What is deliberately *not* checked

- Aesthetic quality. The storyboard is for the human. Optical centring and the
  subtitle budget are the two exceptions that became measurable: they are Gate F3
  and Gate S, not taste.
- Lip-sync style frame accuracy of subtitles; ±1 frame is irrelevant here.
- Pixel-perfect colour. Consistency is enforced by using one palette module.
