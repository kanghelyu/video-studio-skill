# RSI log

Each round is: what the gates measured, what was actually wrong, what changed,
and which gate now fails on the old behaviour. A change that no gate can test
is a note, not a patch.

---

## Round 0 — audit of the legacy pipeline (2026-10-21)

**Measured.** Read `WORKFLOW.md`, the three legacy `SKILL.md` files and all
1814 lines of `pipeline/`. Ran the four font faces against the glyph inventory
the episodes actually use.

**Diagnosed.**

1. `event_timeline.py` check E was vacuous:
   `need = max(obs_end, scene_duration); assert scene_duration >= need` can
   never fire. It looked like a coverage check.
2. No English voice path: `dub_srt_v3.py` defaulted to `zh_female_xiaohe` and
   the workflow assumed Chinese.
3. No environment gate. The first failure of a session was always a missing
   dependency, a missing filter, or a wrong key, discovered 20 minutes in.
4. Subtitles wrapped per character, splitting English words.
5. Avenir Next has no `∈ ∩ ∪ → ↦`; Arial Unicode has all of them but is not
   used as a fallback. Any symbol string risked tofu.
6. Beat times were hand-written in two places (the spec and the scene code) and
   had no mechanism to stay equal after the voice was measured.
7. Nothing re-spaced the beats once real sentence lengths were known.

**Patched.** A new self-contained skill, `math-animation-video` v2.0:
`doctor.py`, `preflight.py` (static + smoke + safe area + glyph audit),
`voices.py` (verified registry), `tts.py` (retry, resume by text hash),
`bounds.py`, `timeline.py` (ten real checks), `render.py`, `mix.py`,
`deliver.py`, plus `manim_lib.py` with a per-glyph font fallback.

**Re-ran.** `doctor.py` → 18/18 PASS. Scaffold → preflight PASS on the template.

---

## Round 1 — first horseshoe episode (2026-10-21)

**Measured.** 8 scenes, 44 cues, 250.70 s. English voice
`en_female_dacey_uranus_bigtts`. Render 7521 frames in 4 m 36 s.

**Diagnosed, in the order the gates found them.**

| # | Symptom | Root cause | Patch |
|---|---------|-----------|-------|
| 1 | `preflight` failed at import: `unhashable type: dict` | the scaffold template was written for `str.format` and left `{{ }}` escapes | template switched to `__TITLE__` + `replace` |
| 2 | `ellipse` raised `y1 must be greater than or equal to y0` | screen y is flipped, so the second corner had a smaller y | normalise with min/max |
| 3 | every horizontal strip rendered 1 px tall | `if h < min_h` written on a signed difference always fires when the sign is negative | normalise before clamping |
| 4 | the bend folded onto itself at mid-animation | blending *positions* between the straight band and the U puts both legs on the same line | interpolate the **bend angle**: straight leg + arc + tangent leg |
| 5 | grid lines cut across the bent band | longitudinal lines drawn as chords between endpoints | sample 60 points; cross-sections may stay straight |
| 6 | `selftest` failed: itinerary `[1,0,0,0,...]` vs `[1,1,1,1,...]` | the nested rectangle for a prefix applies the *last* symbol first | apply `reversed(prefix)` |
| 7 | subtitles sat 480 px left of centre | `FontBook.draw` re-centred each font run on its own start | runs drawn left-aligned from the pre-computed x |
| 8 | scene `setup` froze for **8.8 s** | hand-written beats vs real speech: cue 12's event was 29.5 s but its sentence started at 38.3 s | `retime.py` + the module reads `EV` from `spec.json` |
| 9 | `mix.py` killed with SIGKILL (exit 137), twice | 44 `-loop 1` overlay inputs, then 44 `apad`-ed audio streams, each decoded at full length | subtitles burned in `render.py`; voice summed into one track in numpy |
| 10 | music louder than intended in gaps | ducking constants are ratios of the music's *own* level, and the track was not normalised | `--bgm-rms 0.05` normalises before ducking |

**Re-ran.**

- `preflight`: 8/8 scenes × 3 frames, 70 distinct characters, 0 uncovered.
- `timeline`: PASS, 44 cues, total 250.70 s. Scene `setup` 44.17 s vs
  observation window 40.13 s → the last beat holds 4 s while its sentence
  finishes (was 8.8 s of dead picture).
- `render`: 7521 frames, 250.70 s, drift **0.00 s**.
- `mix`: 3 inputs, 44 s wall clock (was: killed).
- `deliver`: 1920×1080 @ 30.0 fps, h264 + aac 48 kHz stereo, 250.70 s, 11.2 MB,
  mean −22.2 dB, peak −3.1 dB, no gap ≥ 1.2 s.
- Voice alignment: 42/44 cues have their speech inside `[start, start+0.45]`
  with a clear onset; the other 2 follow a short gap from the previous
  sentence, which is the intended behaviour.

**Accepted as a rule.** The animation must read its beat times from the same
file the scheduler reads. Anything else makes retiming a silent desynchroniser.

---

## Round 2 — what is still open

- **Overlay path is untested at scale.** `mix.py` still supports
  `--no-subs` off (subtitle PNGs + overlay). It is known to die above ~40 cues;
  the code is kept for short clips only and should be deleted or chunked.
- **Music loop seam.** A 250 s episode on a 219 s track loops once. The 2 s
  crossfade is inaudible at bed level but measurable. A `--bgm-stretch` or a
  longer library entry would remove it.
- **No BGM auto-selection.** The track is passed by hand. A manifest query by
  theme + `used_count` would close that.
- **`SCENE_DURATIONS` in the module is still a preview hint.** It is derived
  from `observation_ends`, so it cannot drift by more than the hold, but it is
  not the authority. The renderer's timing file is.
- **The gate does not check the picture against the sentence.** A beat could
  show the wrong thing at the right time and pass. That remains a human review
  of the storyboard, deliberately.
