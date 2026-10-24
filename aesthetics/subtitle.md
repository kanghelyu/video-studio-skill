# Subtitle specification

> The subtitle is the **most-read** element in a video, and the place where cheapness gets spotted first.
> Goal: typeset like a top publication, and **never fight the picture**.
>
> **The numbers in this document are not taste; they are gates.** `core/subgate.py` (`vs subgate`) measures
> them one by one, and **S. subtitle budget** in preflight runs on every project; anything below standard exits 1.
> The numbers come from published industry specs, and the source sits behind each one — to change a standard,
> go defeat the source first.

---

## 1. Geometry and provenance (1920×1080 design space)

**Font size is decided by the production-line preset** (`SubStyle.line(name, palette)`: academic/math/story 64/62,
demo/explainer 62/62, product 64/62 — a body face's literal is shorter than a prose face's, so the same ink height needs two more
pixels), and the `subtitle` block of `config.json` governs only the **global geometry** (`max_w / bottom / line_gap / fade`).
The division of labour is deliberate: ink colour and size must know what picture is under them and what this line
is for, while width and position are global.

```
max_w      1306   line-width ceiling = 68% of the frame width (BBC online spec: 68% of the width of a
                  landscape 16:9 video). The old 1560 (81%) was a guess made off the top of a head.
bottom      70    distance from the bottom edge
line_gap   1.26   line height
fade       0.16   edge fade in / out
size_zh     64    preset; measured ink height 5.88% (see §1.7)
size_en     62    preset; measured ink height 6.06%
CONTENT_SAFE_BOTTOM = 820   body content must not cross it (vslib constant)
```

> Geometry used to have two sources: `render.py` re-applied the config on top of the preset, while `vs mix`,
> `vs framesheet` and preflight used only the preset — **two subtitle geometries inside one film**, and the QC
> gate was measuring the one that never shipped. Now the config lands exactly once, inside `SubStyle.line()`,
> and every call site gets the same object.

**Subtitle band**: `y ≥ 1080 - bottom - two line heights`. No picture content (formula, graphic, recording UI)
may enter it.

## 1.5 Legibility is measured, not declared

Before burning in each subtitle, `render.py`:

1. takes the middle frame of the scene and samples the subtitle band's average luma (`vslib.band_luma`);
2. composites the colour the subtitle will actually sit on, given the plate's opacity, and computes WCAG contrast;
3. if it falls below **4.5:1**, swaps ink and plate and prints
   `! <scene>: subtitle swapped for legibility -> 7.9:1 on a band of luma 232`.

Seeing this warning means the scene module never declared `PALETTE_NAME` (`palette_name_of()` can only fall back to
midnight). **Go back and add the declaration**; do not ignore the warning — white type falling on a picture-book
paper ground, measured contrast 1.31:1 with the whole line unreadable, is exactly what this rule was bought with.

**But the mean is the wrong measurement**: one bright object sliding behind a glyph barely moves the band mean
while the type is already mush. So `subgate`'s pixel gate computes the **p95 luma of the plate pixels inside the
glyph boxes**, and takes the **minimum over every frame the cue is visible in** (the darkest moment is what the
audience actually sees):

```
contrast  ≥ 4.5:1   WCAG relative luminance, min over frames, p95 local luma behind the glyph boxes
```

Plate/ink pairing rules:
- Dark scenes (midnight/slate): light type + semi-transparent dark plate; light shadow.
- Bright scenes (paper): ink type + light plate; **no shadow** (on a light plate it only smudges).
- The story line runs without a plate on paper, using a 6-direction page-colour halo instead.

## 1.65 The baseline of a mixed line: punctuation must not "fly"

Any subtitle line containing `$...$` is **painted segment by segment** (text segments alternating with TeX primitives).
Pillow's top/bottom anchors use **that string's own** box, so a lone `，` gets pinned to the line top — in the same
sentence it should sit firmly below the baseline. Measured (i-rotation 4K master): the comma in `上，记` sits
**105px higher** than the neighbouring Han character, reading as `上' 记`; a period glued to a formula's right edge
reads as a degree sign (`i°`). That is the real cause behind the author's original complaint "顿号飞了" (the dun-comma flew).

The engine's approach (`vslib._paint_line`):
- **consecutive text segments are merged into a single run before painting** — only when punctuation shares the
  line's other glyphs does it inherit the line's metrics;
- the line's vertical position is measured once from that run's ink box (relative to the baseline anchor, cached),
  so the text shares one baseline — **not each word centring its own ink**;
- TeX primitives are centred on the line's optical mid-line (`test_typography`'s one-centre-line assertion:
  whole-text vs per-span centre difference ≤ 4% of the size);
- each primitive keeps `CAP_MATH_BEAR = 7` design pixels left and right — TeX boxes are ink-clipped with no side
  bearing; leave no gap and the period touches the formula.

## 1.6 Formulas in subtitles are typeset, not printed

Subtitle text may carry `$...$`, and `subtitle_layer` hands it to TeX, compiles it into a primitive and pastes it
inline. **A formula inside a subtitle is typeset at `CAP_MATH_SCALE = 1.0` — the same size as the line's text
(em-matched)**; the `formula_line` on the canvas is the one that uses the display-level `math_scale = 1.25`.

Measured: at `size 64` with the display-level 1.25, `$|\det A|$` inks 161px while the Han character sandwiched in
the same line inks only 120px — the whole line swells thick and tall mid-sentence, the signature of "machine-made
subtitles"; after em-matching it is 6.16% (inside the passing band), 1px from the neighbouring Han ink.

- The **source code** `$ad-bc=0$` appearing on screen is a defect: this line once shipped like that.
- When a line breaks, `$...$` is an indivisible whole; the adjacent spaces must survive (`î 和 ĵ`, not `î和 ĵ`).
- `\dfrac` in a subtitle gets rewritten to `\frac` (a text-style fraction), because a display-style fraction's
  line box is 1.9× the text-style one — **what must shrink is the expression, not the whole subtitle**.
- Spoken text and subtitle text are two different things: in `narration_cues.json`, `text` is for the eyes (with
  `$`, it gets typeset), `say` is for the ears (the Chinese reading normalized by mathspeech).
- **Formulas are not counted as characters**: `$...$` is a typeset primitive, not something read character by
  character. `subgate` strips these spans before counting, and prints how many it stripped.

## 1.7 Three hard lines in pixels (measured only on finished-film frames, `vs subgate --video` / `--frames-dir`)

| Metric | Threshold | Source |
|---|---|---|
| Single-line ink height (no formula) | **5.5%–6.6% of frame height** | The BBC production font size is about 1/16 of the container height (line height 7–8%); what is measured is **ink**, not the em box. **Judged on the card the engine declares** (`subtitle_layer`'s direct output), not on frame sampling — the semi-transparent plate plus antialiasing makes ink measured on a frame 0.3% shorter, enough to kill a perfectly compliant cue (measured i-rotation cue 5: card 5.74%, frame 5.40%) |
| Frame matches card | **measured ink = card ink ±15%** (`px:match`) | What frames are really good at is answering "is this the one that shipped": a 1080 card pasted on a 4K canvas, a render that never re-ran, a subtitle never burned in — all get caught here |
| Single-line ink height (with `$...$`) | **5.5%–8.0%** | Stacked fractions are naturally taller than prose: measured `$\frac{1}{n}$` at 64px inks 7.36%, while `A^2` inks only 5.1%. The ceiling is split by whether the cue contains maths, otherwise the gate punishes well-set fractions and lets runaway display style through |
| Ink position | vertically inside the central **90%**, horizontally inside the central **75%** | BBC requirement for the 16:9 landscape area: `origin_x ≥ 12.5%`, `origin_x+width ≤ 87.5%`, `origin_y ≥ 5%`, `origin_y+height ≤ 95%` |
| Two-line plate | **must be one rectangle**; the seam between the lines may not let the film's background show through | BBC `fillLineGap` must be true: "There must be no gaps between background areas of adjacent lines" |

The old geometry (`size_zh 54`) measured on 2160 inked **4.7%** — below the 5.5% floor, and **every shipped
subtitle hit it** (no typesetting trick can patch this; the size itself was small). Now 64/62 measure 5.88%/6.06%
and all six production lines land inside the band (`work/audit/caption_probe.py` reruns this table). The plate is
one `rounded_rectangle` drawn by the engine, so the third line passes now; and it will catch any change that
"draws the plate row by row".

## 2. Duration and reading speed (the text half of `vs subgate`, no rendering needed)

| Metric | Threshold | Source |
|---|---|---|
| Lines per cue | **≤ 2 lines** | BBC Subtitle Guidelines: "a maximum subtitle length of two lines is recommended" (16:9) |
| Characters per line (Chinese) | **≤ 16 characters** (punctuation included) | Netflix Chinese (Simplified) Timed Text Style Guide: 16 characters per line |
| Characters per line (Latin) | **≤ 37 characters** | BBC Subtitle Guidelines: 37 characters per line (broadcast Latin) |
| Line width | **≤ 68% of frame width** (1306 design px on 1920) | BBC online spec: 68% of a landscape 16:9 width |
| Chinese speed | **≤ 9 characters/s** | Netflix TTSG: 9 cps (zh); the BBC's 160–180 wpm is the same magnitude |
| Latin speed | **≤ 17 characters/s** (adult) | Netflix TTSG: 17 cps (en) |
| Dwell | **≥ 0.6s; prose ≤ 7.0s, cards containing formulas ≤ 9.0s** | Netflix TTSG: 5/6 s minimum, 7 s maximum — that is the reading speed for **prose**. Measured on this engine's voice: prose cues 2.9–5.4s, one display formula 7.4–9.2s, a four-term series 14.5s. A formula must be readable while it is being spoken, so the tiering works the same way as `MAX_MATH_INK_FRAC`; beyond 9s it is still an editing problem: one cue speaking a whole series must be split |
| Flash gap | **gap ≥ 0.4s** between adjacent cues (or fully continuous) | The BBC's "at least 1 second" is a **writing law for live captioning**; this production line pins each subtitle onto the measured voice-over, the gap is that stretch of real silence, and judging it at 1 s would **fail every cue** (measured: 5 of euler's 10 cues "violate", all real pauses). The real defect is a flash and back: a gap shorter than one beat reads like a dropped frame |
| First cue start | **≥ 0.0s** | A negative start does not exist on the timeline |
| No cue outlives its voice | **card duration ≤ that line's measured speech length + a 0.30s linger** (over by 0.06s is a fail) | The 0.30s is the linger `render.load_subs` adds itself. The denominator is the **audible onset/tail** in `work/bounds.json`; without bounds fall back to the audio container length. A hand-written window, or a re-voice without re-timing, leaves the subtitle hanging 0.4–3.7 extra seconds in silence (measured, samples/euler item 8: speech 2.50s, the card hung for 6.50s) |
| Scene cuts | a cue **must not straddle two scenes**: the cut must fall in a legal gap (continuous, or ≥0.4s) | As above (the engine's own inter-cue gap is GAP=0.6s; gating cuts at 1s vetoes every project by construction) |

**Speed is computed by the ear**: the denominator prefers the **actually audible span** of that voice line
(tail − onset) from `work/bounds.json`; only without bounds does it fall back to the container length in
`voice/meta.json`. Computing speed from the window written in the script smears a 12-character sentence through a
6-second empty shell, the measurement always says "very slow", and what the audience reads is the few seconds the
voice is actually sounding.

**Sentence-split points** (priority):
1. sentence-final punctuation (。！？)
2. commas and semicolons (，、；)
3. before a conjunction (但是 / 而且 / 因为 / however / therefore)
4. between subject and predicate (last resort)

**Forbidden**
- breaking in the middle of a prepositional phrase
- separating a number from its unit (`100` / `°C`)
- leaving the character 的 at the head of a line

## 3. Typesetting

- **Centred** (center anchor at x=960). Left alignment only for code blocks or bilingual side-by-side.
- **One line if it fits**: `wrap_text` no longer hacks every Chinese cue into two "balanced" halves — splitting
  a short line only yields a half-empty plate, wasting frame space and breaking the reading rhythm.
- One line first; when two lines are truly needed, short on top, long below (more stable), the break taking
  **the most even legal kinsoku position**, the two lines' widths within 18%.
- **Latin words are atomic**: breaks happen only between words; `iPhone` never sets as `iPho` + `ne`.
- **Kinsoku tables** (enforced by vslib `_KINSOKU_HEAD/_TAIL`; the single source for every line breaker -- `aesthetics/typography.md` points here):
  - forbidden at line start: `，。、；：？！）》」』】…—·%`
  - forbidden at line end: `（《「『【$¥#`
- **Three lines are never allowed** (a sentence that does not fit 16 characters × 2 lines is a **sentence too
  long**, not a column too narrow).
- Line spacing = size × 1.26 (two lines share one plate; the gap between line boxes is verified against measured
  ink height — a tall box like a fraction enlarges the plate instead of crushing the line above).

## 4. Rendering craft (vslib.subtitle_layer — the following is as measured in code)

```
1. plate: one rounded_rectangle (shared by both lines, so nothing shows through the seam)
        radius = S(20), padding S(34) x S(18), opacity = style.plate_alpha
        (academic/math 78, story 60 (0 on paper), demo/explainer 120, product 96)
2. shadow: drawn only for "dark plate + light ink", offset (S2, S3), ink alpha=160
        -- a shadow under ink on a light plate only smears it (measured on the typesheet's paper band)
3. no plate (story @ paper): a 6-direction page-colour halo instead, offset ±3/±2, alpha=235
4. body ink: style.color, fully opaque; legibility comes from the §1.5 contrast gate, not from dimming
5. edge fade in / out: style.fade (config 0.16s), multiplied into the mask frame by frame
```

**Why is the body type never semi-transparent?** The early spec said alpha=132 ("present but not shouting"), but
52% white type over a bright picture drops straight below 4.5:1 — separation must come from the **plate and the ink
colour** (that is measurable), not from dimming the type (that only makes it harder to read). The `px:contrast` gate
now holds this line: the worst of all frames where the cue is visible, p95 luma inside the glyph boxes.

## 5. Chinese vs Latin

| Item | Chinese | Latin |
|---|---|---|
| Per-line cap | **16 characters** (punctuation included) | **37 characters** |
| Per-cue cap | **32 characters** (2 × 16) | **74 characters** (2 × 37) |
| Speed cap | **9 characters/s** | **17 characters/s** |
| Font size | 64 (measured ink height 5.88%) | 62 (6.06%) |
| Line-height factor | 1.26 | 1.26 |
| Line breaking | between any two characters (kinsoku respected) | at word boundaries (never break a word) |
| Punctuation | full-width | half-width + trailing space |

**Never hyphenate in Latin** (hyphenation is extremely hard to read in video). If a word is too wide, move the
whole word down a line.

## 6. Bilingual subtitles

1. Chinese main line on top, Latin secondary line below.
2. Secondary size = main × 0.72, alpha = main × 0.8.
3. Secondary length ≤ main × 1.4, otherwise compress the translation (not deleting words — **rewriting as an
   equivalent short sentence**).
4. When bilingual lines appear together, the total height must not exceed 180px.

## 7. Relation to the picture

- When a subtitle is on screen, the **main subject must not be inside the subtitle band**.
- **Move the content up, not the subtitle up**: the subtitle block is pinned to the bottom by `SubStyle.bottom`
  (the global 70 design pixels in config); the top edge of a two-line 64px ink block measures at **y=848.7**, and the
  line's plate adds 18px of padding up to **830.7**. The engine has no knob to "nudge one cue upwards" (`bottom` is
  global/per-line, not per-scene), so when important content sits at the bottom of the frame the correct move is
  **to draw that content above 820** — enforced by preflight's gate E — rather than quietly editing one cue:
  editing one means two subtitle geometries inside the same film (§1 just paid tuition for exactly that).
- The structural minimum gap is therefore **820 → 830.7, about 11px (plate) / 28.7px (ink)**. The 140px "one breath
  between formula and narration" feeling must be composed by drawing the formula higher yourself: no gate verifies
  it, so it is a composition target, not a gate.
- During formula explanations the formula is in the **upper half of the screen**, the subtitle at the bottom.
- In screen demos, if the demoed software has its own bottom-bar UI, the subtitle must carry a plate (otherwise
  everything smears together).

## 8. Terminology and numbers

- A technical term may carry its original language in parentheses at first appearance; single language afterwards.
- Numbers use one format: thousands separators, units as symbols (`km/s`, never `公里每秒`).
- Variables quoted from a formula keep the **same shapes** in the subtitle (mono + an italic feel); mixing in
  宋体 (SimSun) is forbidden.

## 9. Self-check list

Run `vs subgate --project <dir>`; it measures each of these and reports **how many times every rule was
violated**; the table below is only for a human pass.

- [ ] no overlap; gaps either absent or ≥ 0.4s (`gap` — a flash shorter than one beat is the defect, real silence is not)
- [ ] Chinese ≤ 9 characters/s, Latin ≤ 17 characters/s (`rate`, on the measured voice length)
- [ ] ≤ 2 lines per cue (`lines`), and no third line swallowed by an ellipsis
- [ ] per line ≤ 16 characters (zh) / ≤ 37 characters (Latin) (`chars/line`)
- [ ] line width ≤ 68% of the frame (`width`)
- [ ] dwell ≥ 0.6s and ≤ 7.0s (cards with formulas ≤ 9.0s) (`dwell`)
- [ ] no card exceeds its speech's measured length + 0.30s linger (`bounds`, denominator from `work/bounds.json`), no cue straddles a cut (`scene`)
- [ ] ink height = 5.5%–6.6% of frame height, cues containing `$...$` relaxed to 8.0% (`px:height`, needs frames)
- [ ] ink inside the central 90% × 75% region (`px:region`, needs frames)
- [ ] the two lines share one plate rectangle, the seam shows no background (`px:seam`, needs frames)
- [ ] contrast ≥ 4.5:1, the minimum over all visible frames, p95 luma inside the glyph boxes (`px:contrast`)
- [ ] no short sentence that fits was forced onto two lines
- [ ] the two lines' widths differ by ≤ 18%
- [ ] no Latin word broken; no kinsoku-forbidden characters (，。、：；？！) at a line head or tail
- [ ] no picture content inside the subtitle band
- [ ] body type fully opaque, separation from the plate/halo; edge fade uses `style.fade` (config 0.16s)

## 10. Supplementary laws (appended automatically by RSI)

- A hard cap of **32 characters per cue** (2 lines × 16); anything over must split at a semantic unit, truncating
  with an ellipsis is not allowed. ~~Formerly 22 characters per cue~~: 22 characters on one line at 81% width
  measured 37% longer and 33% faster to read than the platform standard — that was the source of the "machine
  flavour"; the line now follows Netflix's 16 per line and the BBC's two-line cap.
- ~~In formula frames, the vertical gap between the subtitle's bottom edge and the formula's bottom edge must be
  ≥ 140px, enforced by a preflight gate~~: **no such check exists in preflight** (`grep 140 core/preflight.py
  core/subgate.py core/layoutcheck.py` is empty). The gate that does exist is E: no content box may cross y=820;
  the subtitle band starts at 840 and the two-line ink at 848.7. So the structural guarantee is ~11–29px, not
  140px. The 140px stays as §7's composition target.
