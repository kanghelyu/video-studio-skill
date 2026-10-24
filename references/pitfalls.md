# Pitfalls, with the measurement that found each one

Every entry here cost real time. The number in brackets is what the check
actually measured, not an impression.

## Audio and timing

**TTS metadata lies.** Doubao's `lead_in` was off by up to 0.84 s on sentences
beginning with a formula token. Two sentences overlapped in the delivered file.
→ Measure onset/tail from the decoded waveform (`bounds.py`), never from the
response JSON.

**A scene whose picture finishes early freezes for seconds.** With hand-guessed
beat times the animation ran 8.8 s ahead of the voice by the end of a 7-sentence
scene: the last 9 s were a still frame. → `retime.py` re-spaces the beats from
the measured speech, and the animation reads its beat table from `spec.json`,
so re-timing cannot desynchronise the code.

**`GAP` is a floor, not a target.** Setting it to 0.3 s "to sound snappier"
produced overlapping subtitles, because the subtitle window is
`[start - pad, tail + pad]` and two adjacent windows met in the middle.

## Video

**No libass, no drawtext.** The local ffmpeg build has neither. Subtitles must be
transparent PNGs composited with `overlay enable='between(t,a,b)'`. Asking for
`-vf subtitles=` fails at the last step, after the whole render.

**A malformed lavfi probe kills the process silently.** `doctor.py` originally
passed a labelled filter *graph* to `-f lavfi -i`, which is not a filter chain;
the process died with exit 137 and printed nothing, because stdout was buffered.
→ Probe each filter with a valid single chain, flush prints, and put a timeout
on every subprocess.

**`amix` with one input is not a valid probe.** It needs at least two; probing
it with one either fails or hangs. Use two `sine` sources.

**Concatenating scenes of different lengths silently drifts.** If `timing.py` is
stale, each segment has the old duration and the total is off by seconds. →
`render.py` compares the concatenated length against `TOTAL` and reports the
drift; `--resume` refuses a segment whose duration differs by more than a frame.

## Drawing

**Position-blending a straight band into a horseshoe folds it onto itself.** At
the halfway point both legs sit on the same line and the fill turns into a
mangled polygon. → Interpolate the *bend angle* instead: a straight leg, an arc
of angle φ, and a tangent leg. φ = 0 gives the straight band, φ = π the
horseshoe, and the strip never self-intersects.

**Longitudinal grid lines drawn as chords cut across a bent band.** A line from
`f(0, k)` to `f(1, k)` is a straight chord through the bend. → Sample 60 points
along the band. Cross-sections may stay straight: the normal is constant along
them.

**A `min_h` clamp applied to a flipped interval makes every strip 1 px.** PIL
raises "y1 must be greater than or equal to y0" for a negative height; a
`if h < min_h` guard written on a signed difference always fires when the sign
is negative, so every strip silently became a hairline. → Normalise with
`min`/`max` before clamping.

**The itinerary prefix is built from the *last* symbol inward.** The set of
points whose itinerary starts `(s1, s2)` is `S_s1(S_s2([0,1]))`, not
`S_s2(S_s1([0,1]))`. The nested rectangles were correct-looking and pointed at
the wrong place; the assertion in `selftest()` caught it (`[1,0,0,...]` vs
`[1,1,1,...]`).

## Type

**Avenir Next has no arrows, no `∈`, no `∩`.** Drawing a string containing them
produced tofu. → `FontBook` splits each string into runs by cmap coverage and
draws each run with the first face that has the glyph (Arial Unicode as the
fallback). The audit in `preflight.py` checks the union of all strings.

**Character-by-character wrapping breaks English words.** The legacy mixer
wrapped by character, so "horseshoe" became "horsesho" + "e". → Wrap by word
for Latin script, by character for CJK.

**Superscript Unicode (`⁻¹`, `ⁿ`) exists only in the fallback face** and looks
slightly off next to Avenir. Use `x^-1` in body text.

**Centring a text sprite centres its em box, not its glyphs.** A sprite sized
from font metrics (`height = size * 1.75`, drawn at anchor `"lt"`) and then
centred in a pill, card or panel leaves the visible ink sitting visibly high:
the glyphs never fill the em box. `work/audit/ink_audit.py` on this studio's own
faces: 9 of 9 text-in-container call sites sat 12.5 to 44.5 design pixels off
centre, and the offset is approximately 0.35 x the font size, in Chinese as
well as in Latin. That is what the author saw and rejected ("字都没在框里居中");
it is a measurement, not a taste question. → Build the container from the ink
(`hug`) and place the label on the ink (`blit` / `ink_anchor`), never on a font
metric. Preflight gate F3 fails any label off by more than 1.5 design px.

**A hand-rolled text sprite re-imports both defects.** `Image.new` +
`textbbox` + `paste` gives you an em-box rectangle to centre (above), and once
the raster has been blurred, faded or rescaled nothing downstream can recover
where the letters are. → `vslib.text_sprite` crops to the ink plus a
transparent `bleed` (so blur/wipe/fade have room) and carries `.ink`,
`.ink_w`, `.ink_h`, `.advance`, `.label`; `.with_img()` / `.scaled()` /
`.tint()` preserve that geometry through an effect pass.

## Process

**The gate that could never fail.** The legacy timeline check computed
`need = max(observation_end, scene_duration)` and then asserted
`scene_duration >= need`, which is true by construction. It looked like
coverage and checked nothing. → Compare against the observation window and
against each cue's speech end separately.

**Rendering before the gate is green** wastes 5–10 minutes per attempt and
hides the real error. The pipeline scripts exit non-zero for a reason; do not
`|| true` them.

**Never `rm` the work directory.** Move it to the trash after the user
confirms the delivered file. A re-render with the TTS cache gone costs real
money.
