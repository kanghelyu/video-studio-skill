# Design -- typography, colour, subtitles, composition, motion

This file owns how every frame looks. A number here is either engine-enforced (the gate that holds it is
named) or the residue of a measured incident; taste is not a number.

## Typography

A role is a use, not a font. All on-screen text goes through `vslib.ROLE_FACES`; calling `ImageFont.truetype` directly is forbidden.

| Role | Use | Chinese | Latin | Note |
|---|---|---|---|---|
| `display` | cover title, chapter cards, subject digits | 得意黑 Smiley Sans | Playfair Display 800 | poster weight, few appearances per film |
| `title-serif` | academic headings, theorem names | 思源宋体 900 | Playfair Display 700 | same serif temperament as the LaTeX |
| `brush` | picture book, inscriptions, emotional landing | 马善政毛笔楷书 | Fraunces 700 | paper line only, ≤ 1 place per screen; no Greek/maths glyphs -- forbidden beside a formula |
| `prose` | narration captions, quotations, running text | 霞鹜文楷 | Source Serif 4 550 | what the audience reads most |
| `prose-bold` | key conclusion inside a caption | 思源宋体 700 | Source Serif 4 700 | WenKai has no bold axis -- change family, do not stroke |
| `prose-en` | English-only captions | — | Source Serif 4 550 | |
| `serif` | secondary print, figure notes, sources | 思源宋体 500 | Source Serif 4 450 | |
| `body` | dense annotation, terminal plates | 思源黑体 480–500 | Inter Medium | sans only here; Inter is an interface font, demoted to this role |
| `mono` | code, paths, logs | 思源黑体 (fallback) | JetBrains Mono | |

Aliases still parse: `title/accent→display`, `heading→body-bold`, `caption→serif`, `subtitle/narration/quote→prose`, `code/terminal→mono`, `story→brush`.

- At most **3 font roles per screen**; one role keeps one weight throughout a film.
- Variable fonts drive the real `wght` axis. **Never synthesise bold** on brush/kai faces (a stroke fills in
  the brush tip); need heavier → change role (`prose` → `prose-bold`). `FontBook.face_report(role, weight)`
  prints what resolved; `python core/typesheet.py --out work/typesheet.png` -- look at it before work.
  `face_report()` showing `msyh/simsun/simhei` as a workhorse is a missing-font signal: install the file.
- U+2009 THIN SPACE between a digit and its unit; 0.12em gap between Chinese and digits.

**Mixed scripts (engine-enforced)**. `FontBook.runs()` dispatches per character: `zh:` serves Han and Chinese
punctuation, `lat:` Latin and Greek; digits and ASCII symbols follow the neighbouring letters. A line has
**one baseline**, set from the first run's ascent, every other run lands with `"ls"` -- Pillow aligns runs by
the top of the em box and the CJK/Latin em boxes differ in height (measured on sorting-lower-bound: the `n` of
`n 阶乘` sat 4.3 design px above the `h` of the neighbouring `h 至少`, same role, same size). Contract:
`core/test_typography.py::test_latin_sits_on_the_cjk_baseline` (at size 48 the Latin ink bottom sits 9 output
px from the Han ink bottom, ±4). The old recipe "shift Chinese down by (Latin ascent − Chinese ascent) × 0.06"
never took effect; never patch an offset by hand inside a scene.

**The type ladder** (`vslib.TYPE_LADDER`, design px; take a rung with `vslib.type_px(n)`, never typed numbers):
`34 44 56 70 88 110 138`, rungs ≥ 1.25 apart. 34 = caption (notes, sources, ticks, cell numbers), 44 = body,
56 = heading, 70/88 = title, 110/138 = display, cover and chapter cards only ≤ 3 times per film. The ladder
starts at 34 because 34/28 = 1.21 was itself a timid step (`test_type_ladder_is_a_ladder` caught that rung).
Two sizes in one frame with ratio < 1.10 FAIL outright; 1.10–1.25 prints `!` -- over 32 finished films 66 pairs sat within 1.10x of each other, the trace of adjusting by 2 px by feel.

**Ink-height floor** (`layoutcheck.MIN_LABEL_INK_FRAC = 0.020`): every picture label (a multi-line `aligned`
formula counts as one line's ink) must ink ≥ 2.0% of frame height (21.6 design px). A 26px Latin tick inks
19px (1.8%) and reads as texture; 34px is enough. The floor used to skip corner-anchored labels (`lt/rb`), so
dense chart annotations walked around it -- they go through the size gate now; only the centring gate still
ignores them. The caption band has its own floor (5.5%, see Subtitles).

`vs layoutcheck` judges five things (same source as preflight's F3): optical centring, container grew with
content, ink floor, ink-box overlap (`_clash_pairs`: intersection > 6% of the smaller box is a `clash`, the
report names both labels), and the ladder. F3 also samples the midpoint of every animation window (capped at
`preflight.MAX_TRANSIT_SAMPLES = 8`): occlusion while a plate moves appears only in middle frames
(conv-step's '1' and '-2' sharing 16 design px was caught at 50%). What it still cannot see: leader lines
crowding small labels into one quadrant without ink overlap -- region density has no trustworthy threshold (see Composition).

**Tracking**: large Chinese title (≥ 84px) −0.02em (big type has force only when tightened); Chinese body 0;
Latin all-caps title +0.04em; Latin body and digits/formulas 0. **Leading**: Chinese paragraphs 1.5–1.7 ×
size, single-line title 1.0–1.1; paragraph gap = 0.8 × leading, never smaller. **Punctuation**: full-width
marks, dash `——` (two U+2014, `--` forbidden); U+2006 SIX-PER-EM SPACE between Chinese and Latin/digits.

**Line breaking** (`vslib.wrap_text`, priority fixed): 1. punctuation (。！？；，), 2. spaces (Latin words are
atomic), 3. any two Han characters under kinsoku, 4. two-line balance (`_balance2`; the ≤ 18% width tolerance
is owned by Subtitles), 5. still too wide → reduce size (−2px steps, floor 36px) → ellipsis. A non-caption
line longer than 34 CJK / 72 Latin characters is a defect.

**Optical centring: align the ink, not the em box.** Ink sits ≈ 0.35 × size higher than em-box centring, in
Chinese and Latin alike (`work/audit/ink_audit.py`: 9/9 call sites off by 12.5–44.5 design px). Build
containers from ink (`hug(spr, pad_x, pad_y)`), place by ink (`blit(img, spr, (cx,cy), "mm")`, `ink_anchor`,
`book.draw`'s `t/m/b`). Gate F3: ink centre vs box centre > 1.5 design px is red. Never derive a container
from `book.length()` + size × 1.75. A row of chips/pills shares one width -- owned by Composition.

**Bilingual captions** (secondary line under the Chinese main line): secondary size = main × **0.72**, alpha
= main × 0.8, secondary length ≤ main × 1.4 (else rewrite as an equivalent short sentence, never delete words), combined height ≤ 180px.

**Outlines and shadows**: dark type on light plate -- no outline, `soft_shadow(radius=26, alpha=90)`; light
type on dark plate -- no outline, ink `#eef3f8`, never pure white (it glares); complex background -- plate
`panel(alpha=170, radius=22)`, an outline is forbidden (it dirties the type); formulas -- no outline, no
shadow. Captions never take coloured outlines, glow or multiple strokes. Weight meanings: `Regular` statement,
`Medium` body, `SemiBold` headings, `Bold` key conclusions and the core formula, `ExtraBold/Black` cover and
slogans only ≤ 5 per film. Do not bold to emphasise: ≤ 2 bolded fragments per screen, each a real semantic
centre. Fonts live in `fonts/` with their licences beside them (all SIL OFL or free commercial); adding one
takes all five steps: file in, licence in, registered in `ROLE_FACES`, `typesheet.py` looked at, inventory
updated.

## Colour

**Palettes** (`vslib.PALETTES` -- every number printed from `palette()`, measured):

| Name | Use | Background | Panel | Text | Semantics |
|---|---|---|---|---|---|
| `midnight` | **default**, math/academic | `#0c1422`→`#101b2c` | `#121f31` (edge `#36485d`) | `#eef3f8` | yellow `#f7c948` / blue `#5494eb` / green `#4cc286` / red `#eb5c5c` / purple `#a882eb` / cyan `#50cbd6` / orange `#f29648` |
| `paper` | bright/story/commercial | `#f7f2e8`→`#f0e9db` | `#fffcf5` (edge `#d6cab6`) | `#383028` | blue `#426e9e` / brick `#c44a3f` / green `#568c5c` / yellow `#d89e2a` / purple `#8060a8` |
| `slate` | neutral grey-blue, software demos | `#161a20`→`#1c2129` | `#222832` (edge `#424c5c`) | `#f0f4fa` | yellow `#facc58` / blue `#609cf4` / green `#58c88c` / red `#f06060` / purple `#b08cf0` |

Support colours (`muted`/`dim`/`axis`/`grid`) exist in all three; annotation hierarchy is built with them, not by altering semantic colours. Only these three are real names. `chalk` and `ink` were documented proposals never
implemented -- using them raises `KeyError` outright (`vslib.palette()` errors and lists the names instead of
silently falling back; a silent fallback means "asked for a dark ground, got some other palette" and still
passes all green). The table used to be made up -- in midnight only white, yellow and blue matched the prose,
all four paper numbers were wrong, and "one colour, one meaning" broke the moment an agent looked one up. One
palette per video, never switched mid-film; academic → `midnight`, story → `paper` or a custom palette keyed
to the artwork, software demo → midnight/slate/paper with a clear lightness gap from the demoed UI.

**Background**: lightness L\* ∈ [6, 22] dark / [88, 96] light (mid grey is the ugliest possible background; the
rule used to read [8,22] and the engine's own midnight ground L\* 6.3–9.6 failed it first; paper 95.6→92.5,
slate 9.1→12.6). Dark grounds take a very light gradient, end-to-end lightness difference ≤ 6. Never
background texture, noise or grid (unless the grid is the teaching content), never decorative shapes to "fill
the frame" -- emptiness is fullness.

**Semantic colour, not free to change** (midnight values; change names with the palette, never meanings):
yellow = the emphasised object / protagonist / current focus; blue = structure, guide lines, secondary; green
= correct, converging, holds; red = wrong, diverging, counterexample; purple = abstract concept, mapping,
transformation; cyan/orange only when the five do not cover; grey `muted #a8b6c6` / `dim #515f71` = secondary
note / faded out. One colour = one meaning, start to finish; never reassign neighbours because it looks nicer.

**Contrast**: body text target ≥ 7:1 (WCAG AAA), large headings ≥ 4.5:1, graphic strokes ≥ 3:1. **The gate
enforces only 4.5:1** (`vslib.enforce_subtitle_contrast`, same number as subgate's `px:contrast`) -- 7:1 is a
typesetting target, not a shipping line; say which one blocks you. A formula on a dark ground is a brightened
colour (`#eef3f8`), never a whole saturated formula (it turns to mush). Contrast is measured by `vs subgate`,
never by hand from luma percentiles (a white-on-dark-panel reading came out 4.78:1 by hand where the gate read 7.85:1); the gate mechanics live in Subtitles.

**Saturation is CIE Lab C\*, not HSV S** (the midnight ground is HSV 65% yet looks flatter than a grey-blue --
C\* 10.8): background ≤ 14 (measured 10.8–13.0 midnight, 5.4–7.6 paper, 4.8–6.1 slate), panel/grid ≤ 18,
primary text ≤ 4, semantic colours 40–70. `C* = hypot(a,b)` after Lab conversion. The 26-point gap between
background and semantic colour is the numeric form of "quiet background, meaningful colour". **The most common
failure**: `#f7c948` over a large area -- yellow ≤ 8% of the frame or it looks cheap immediately.

**Alpha semantics**: 255 subject and caption body (separation comes from the plate); 120 demo plate / 78
academic plate / 60 story plate (0 on paper -- a halo instead); 90 shadow; 60 guide lines and grid; 35 an
object that left the stage but must leave a trace. Caption body alpha 132 (`vslib.SUB_ALPHA`) is dead -- 52% white over a bright picture falls below 4.5:1; the engine removed it.

**Fades** use `vslib.fade_alpha` (one shared curve); never fade with linear alpha. **A shape that fades in
must use `fade_fill()`, never `over()`**: the picture layer is RGB and `over(base, col, 0)` returns the panel
colour itself, so a half-faded shape is a rectangle drawn in the background colour -- measured on
hashtable-o1 22.3s, the highlighted cell erased cell 3 of the table before its alpha came up and left a grey
ghost at alpha 0.02. Where width grows from 0 with the animation no erasure mark is left, but do not rely on
it: whenever a shape lies over other content, `fade_fill` (it returns `None` at alpha 0, and Pillow paints nothing for `fill=None`).

Chinese strokes are denser: on a dark ground start at `#eef3f8`, never `#c8d0d8`; a Chinese heading in a
semantic colour drops saturation 10% (a large Chinese colour block shouts more than a Latin one).

## Subtitles

The most-read element, and the place cheapness gets spotted first. `vs subgate` measures everything below;
preflight's S-gate runs on every project; below standard exits 1.

**Geometry** (1920×1080 design space): size comes from the production-line preset `SubStyle.line(name,
palette)` (academic/math/story 64/62, demo/explainer 62/62, product 64/62 -- a body face's literal is shorter,
so the same ink height needs two more px); `config.json`'s `subtitle` block owns only the global geometry:
`max_w 1306` (68% of frame width, BBC online spec; the old 1560 = 81% was a guess), `bottom 70`, `line_gap
1.26`, `fade 0.16`. The config lands exactly once, inside `SubStyle.line()` -- `render.py` used to re-apply it
on top of the preset while `vs mix`/`vs framesheet`/preflight used the preset alone: two subtitle geometries
in one film, and the gate measured the one that never shipped. `CONTENT_SAFE_BOTTOM = 820` (vslib); the band
is `y ≥ 1080 − bottom − two line heights`, and no picture content enters it.

**Legibility is measured**: before burning, `render.py` samples the band luma of the scene's middle frame and
swaps ink/plate below 4.5:1, printing `! <scene>: subtitle swapped for legibility -> 7.9:1 on a band of luma
232`. That warning means the scene never declared `PALETTE_NAME` (`palette_name_of()` can only fall back to
midnight) -- go declare it; white type on a picture-book paper ground measured **1.31:1**, the whole line
unreadable; that incident is what the declaration rule was bought with. But the band mean is the wrong
measurement: one bright object behind a glyph barely moves it, so `px:contrast` takes the **p95 luma inside
the glyph boxes, minimum over every visible frame** of the cue. Pairing: dark scenes light type +
semi-transparent dark plate + light shadow; paper gets ink type + light plate, **no shadow** (it only
smudges); story on paper runs plateless with a 6-direction page-colour halo.

**Caption budget -- owned here once** (`vs subgate`; other files point here):

| Metric | Threshold | Source |
|---|---|---|
| Lines per cue | ≤ 2; a sentence not fitting is a sentence too long, not a column too narrow | BBC Subtitle Guidelines |
| Chars per line | ≤ 16 CJK (punctuation included) / ≤ 37 Latin | Netflix TTSG / BBC |
| Line width | ≤ 68% of frame width (1306 px) | BBC online spec |
| Speed | ≤ 9 CJK chars/s / ≤ 17 Latin chars/s | Netflix TTSG |
| Dwell | ≥ 0.6 s; prose ≤ 7.0 s, formula cards ≤ 9.0 s | Netflix 7 s max is prose; measured on this voice: prose 2.9–5.4 s, one display formula 7.4–9.2 s |
| Flash gap | ≥ 0.4 s between cues, or fully continuous | the BBC's 1 s is a live-captioning law; here the gap is real silence and 1 s failed 5 of euler's 10 cues, all real pauses. The defect is a flash and back |
| Outlives voice | card ≤ measured speech + 0.30 s linger (over by 0.06 s fails) | denominator is the audible onset/tail in `work/bounds.json`; a hand-written window left a card hanging 4 s past its speech (euler item 8: speech 2.50 s, card 6.50 s) |
| Scene cuts | a cue must not straddle two scenes | the cut must fall in a legal gap; the engine's own GAP is 0.6 s |
| First cue | ≥ 0.0 s | a negative start does not exist |

Speed is computed by the ear: the denominator is the audible span from `work/bounds.json` (fall back to the
container length only without bounds); computing from the script's window smears a 12-character sentence
through a 6-second empty shell. Hard cap 32 characters per cue (2 × 16): over it, split at a semantic unit --
truncating with an ellipsis is not allowed (the former 22 per line at 81% width measured 37% longer and 33%
faster to read than standard: the source of the "machine flavour").

**Ink heights** (measured on finished-film frames, `vs subgate --video`): 5.5%–6.6% of frame height without
maths, 5.5%–8.0% with `$...$` (a stacked fraction is naturally taller; the split ceiling keeps the gate from
punishing well-set fractions while letting runaway display style through). Judged on the card the engine
declares, not on frame sampling -- plate plus antialiasing makes frame-measured ink 0.3% shorter, enough to
kill a compliant cue (i-rotation cue 5: card 5.74%, frame 5.40%). The old `size_zh 54` inked 4.7% on 2160 --
**every shipped subtitle was below the floor**; no typesetting trick patches a small size. `px:match` requires
frame ink = card ink ±15% (catches a 1080 card on a 4K canvas, a render that never re-ran). Ink inside the
central 90% × 75%; a two-line plate is one rectangle, the seam may not let the background through (BBC `fillLineGap`).

**Mixed lines: punctuation must not fly.** A line carrying `$...$` is painted segment by segment; Pillow's
anchors use each string's own box, so a lone `，` gets pinned to the line top (measured on i-rotation: the
comma in `上，记` sat **105px** above its neighbours, reading `上' 记`; a period glued to a formula reads `i°`
-- the real cause behind "顿号飞了"). The engine merges consecutive text segments into one run before painting
and measures the line's vertical position from that run's ink once; TeX primitives centre on the line's
optical mid-line (whole-text vs per-span centre ≤ 4% of size); each primitive keeps `CAP_MATH_BEAR = 7` design
px side bearing -- TeX boxes are ink-clipped, leave no gap and the period touches the formula.

**Formulas in subtitles are typeset, not printed.** `CAP_MATH_SCALE = 1.0`, em-matched with the line: at
display-level 1.25, `$|\det A|$` inked 161px beside a 120px Han character -- the machine-made-subtitle swell.
LaTeX source appearing on screen is a defect (one line shipped like that). `$...$` is indivisible at a break,
adjacent spaces survive; `\dfrac` is rewritten to `\frac` (a display fraction's box is 1.9× the text style --
shrink the expression, not the subtitle). `narration_cues.json`: `text` is for the eyes (gets typeset), `say`
for the ears (mathspeech-normalised). `$...$` spans are not counted as characters; subgate strips them before
counting.

**Typesetting**: centred at x=960 (left only for code or bilingual side-by-side). One line if it fits --
splitting a short line into two "balanced" halves yields a half-empty plate. Two lines: short on top, widths
within 18% (`_balance2`), break at the most even legal kinsoku position. Kinsoku (vslib
`_KINSOKU_HEAD/_TAIL`, the single source for every line breaker): forbidden at line start
`，。、；：？！）》」』】…—·%`, at line end `（《「『【$¥#`. Latin words are atomic, **never hyphenate**; a
too-wide word moves down whole. Three lines are never allowed. Line spacing = size × 1.26; a tall box like a
fraction enlarges the plate instead of crushing the line above.

**Rendering** (`vslib.subtitle_layer`, as measured in code): one `rounded_rectangle` plate shared by both
lines (radius 20, padding 34×18, opacity academic 78 / story 60 (0 on paper) / demo 120 / product 96); shadow
only for dark plate + light ink, offset (2,3), ink alpha 160; no-plate story uses the halo (offset ±3/±2,
alpha 235); body ink fully opaque -- legibility comes from the contrast gate, not from dimming the type; edge
fade `style.fade` (0.16 s) multiplied into the mask frame by frame.

**Relation to the picture**: the main subject is never inside the band. Move the content up, not the subtitle
up -- `bottom` is global, there is no per-cue knob; a two-line 64px block tops out at y=848.7, the plate at
830.7, so the structural gap is 820 → 830.7, about 11px (28.7px to the ink), and gate E defends only the 820
floor. The 140px "one breath" feeling is a composition target you draw yourself; no gate checks it
(`grep 140 core/preflight.py core/subgate.py core/layoutcheck.py` is empty -- a doc once claimed a gate that
did not exist). In demos where the software has its own bottom-bar UI, the subtitle must carry a plate.
**Burned, not composited**: `render.py --cues` burns subtitles into the frame (word-wrapped, centred,
measured). Compositing one overlay input per cue dies at ~40 cues -- the overlay path in `mix.py` is for short
clips only.
Terms carry their original language in parentheses at first appearance, single language after; numbers use one
format (thousands separators, unit symbols `km/s`); variables quoted from a formula keep the same shapes (mono
+ italic), no 宋体 in them.

## Composition

**Safe area** (engine constants `vslib.DESIGN_SAFE_*` / `CONTENT_SAFE_*` / `SUBTITLE_SAFE_*` are
authoritative): side margin 48, body safe top 64, body safe bottom **820**, subtitle band y ∈ [840, 1080].
Every body element stays inside [48, 64]–[1872, 820]; no non-subtitle pixel enters the band. Not the broadcast
5% (96px all sides): those numbers are for live action with subtitles outside the picture; here the burned
band eats 22% of the lower frame, so the floor is strict vertically (giving way to subtitles) and generous
horizontally (giving way to number lines, tables, coordinate systems -- a forced 96px margin squeezed tables
past legibility). Preflight's E gate fails any body label below 820 (`core/preflight.py:299`; caught
wagon-wheel's `sixty t=5.8: bbox bottom 850 > 820`); `content_bboxes()` reports design pixels -- do not multiply by a scale inside the scene.

**One claim, one focus.** Every frame has exactly one visual focus; the test: shrink the frame to 96px wide --
can you point at the subject? Techniques in priority: lightness contrast (subject bright, rest dark), size
(25–45% of frame), saturation (subject coloured, rest desaturated), whitespace (≥ 30% of the subject's width
around it). Never use two techniques to emphasise two elements; compare two objects by colour, not by bolding
or enlarging both.

**Density**: content occupies 55–70% of the content area, never fills it; whitespace around a text block ≥
font size × 0.8. Per-frame caps: cover = 1 title + 1 line; explainer = 1 subject + ≤ 3 annotations; formula =
1 formula + ≤ 1 note; list = ≤ 4 items of ≤ 12 chars; recording = 1 interaction focus. Over the cap means
split across frames -- 3 extra seconds beat a crammed frame. The honest note: **region density has no
trustworthy threshold** -- the eye reads crowdedness where ink boxes never touch (measured gaps −1.8px /
42.5px read as crowded); do not pass a gap threshold off as one (measurement script:
`work/audit/clash_measure.py`).

**Balance**: subject centred (x=960) by default; off-centre lands on thirds (x ∈ {640, 1280}, y ∈ {360, 720});
a heavy element needs a visual counterweight on the other side or the frame tips over. **Containers**: a
container hugs its content (`hug`) -- three words in a fixed rectangle read as an unfilled form field. A row
of chips/pills shares one width (`hug(..., min_w=<widest>)`); two columns left-align on one shared x and the
whole block centres by the widest row (row-by-row centring makes a sawtooth edge); a side-by-side pair takes
the wider width -- a pair should have one outline.

**Layer order, always: grid → geometry/arrows → text** (panels repeat it internally). The alpha ladder: L0
background still; L1 grid/axes alpha ≤ 60; L2 secondary objects ≤ 170; L3 the subject 255; L4 focus
annotations (arrows, rings, accent); L5 captions 255, separated by the plate. Adjacent layers differ by a
recognisable lightness/opacity step ≥ 25% or the hierarchy collapses.

**Formula composition** (academic line): horizontally centred, y ∈ [380, 560]; single line 120–180px tall,
multi-line aligns on `&=`; the part under discussion is yellow, the rest `#eef3f8`; derivations appear line by
line, past lines alpha 90, current line 255. Formulas are re-rendered with dvipng, never stretched as an image.

**Screen recording**: window maximised or centred (margin ≤ 120px); non-focus regions dimmed by a black
alpha-120 mask; the cursor gets visual emphasis (an expanding ring on click); complex UI is shown by local
zoom (scale 2.0 + pan), never by shrinking the whole frame. **Story/picture book**: subject 30–50% of frame,
off-centre on thirds; background desaturated and low-contrast for depth; ≥ 1 flat large colour block per
frame (sky/ground/wall); lightness gap ≥ 30% between subject and background.

## Motion

Motion with intent; meaningless animation is the biggest single source of the cheap look. `vslib` has intent
names for scenes, `motion.py` has curve names (the `EASINGS` table behind `M.ramp`); the shipped films run on
the curve names -- measured: `expo_out` 212, `cubic_in_out` 29, `smoothstep` 11, `quint_out` 6, `back_out` 3,
`linear` 2. A document that lists only the intent names is a phantom menu. `ease`/`ease_in_out` (smoothstep
`3t²−2t³`, the same function spelled twice) is the zero-velocity-at-both-ends default and the camera move;
`ease_out` (`1−(1−x)³`) settles into place and owns entrances; `expo_out` has an even slower tail; `quint_out`
glides a pointer into position; `expo_in`/`quad_in` start slow and end fast -- exits;
`circ_out`/`back_out`/`elastic_out`/`spring` overshoot; `anticipate` winds up backwards for a key departure.

Laws: entrances use `ease_out`/`expo_out`; **exits never `ease`** (a symmetric smoothstep reversed is not a
reversal -- exit needs `expo_in`/`quad_in`). **Linear movement is forbidden**: the one exception is when
constant speed is itself the content (euler's θ sweeping uniformly; a train cruising). Translation must stop
by itself -- zero velocity at both ends (`ease_out` reaches zero only at the end, so it belongs to entrances,
not to moves that "stop somewhere"). Overshoot only when the physics says so (dragged pointers, spring-back);
diagrams, formulas and axes keep `max(progress) ≤ 1.0` -- Remotion's spring overshoots by default, copying the
defaults makes a schematic jump rope. `ease_back`/`spring` are limited to covers and slogans (≤ 3 per film),
banned in academic content. **Whole-block fades are forbidden** (everything appearing at once reads as a
jump; stagger, below).

**Durations**: micro 0.16–0.25 s (the subtitle edge fade is `config.subtitle.fade` 0.16), short 0.35–0.5 s
(entrances, annotations), medium 0.7–1.0 s (formula transformations, camera), long 1.4–2.0 s (chapter
changes). In an 8-second scene total animation ≤ 3 s; quiet costs more than motion. **Every move must land**:
one beat = action + ≥ 1.0 s still frame; a picture of pure action gives the audience no structure to read.
**Static stretch over 6 s inside a scene is forbidden** -- something must move, grow or be pointed at.
Entrances are slower than exits ≈ 1.3:1 (NN-g: 300ms in / 200–250ms out; the eye predicts the point of rest,
the outbound leg needs prediction time, the return does not); a matched in/out pair never shares one duration.
"Should this be slower?" is almost always no -- animations being too long is far more common than too short.

**Stagger follows the element count** (`M.stagger_plan(n) -> (run_time, lag)`, asserted in
`core/test_motion.py::t_ramp_stagger`: n=4 → 1.0/0.2, n=20 → 2.0/0.4, n=40 → 2.0/0.2):

```
run_time = 1.0s (n < 15) else 2.0s
lag      = run_time × min(4 / max(1, n), 0.2)
```

A fixed 0.12 by feel turns 30 elements into one solid block fading in. The window holds the final veto:
`lag = min(the rule's lag, (window − single duration)/(n − 1))` -- measured on pvalue-meaning h0, 40 points
staggered 0.24s put the last point's fade-in at 15.1s against a 12.8s cell: **the last ten points never
appeared**. Preflight's gate D blocks it (it reports the latest window, not the earliest: the earliest says
0.1s got clipped, the latest says ten points went missing). `M.stagger(..., delta=0.08)` is the default when
nobody counted the members; `cap` stops the 50th member popping out after 4s.

**Camera**: the camera does not rotate or scale with the mathematics -- it may zoom to keep an object in
frame, and that is the only allowed move. Push/pull scale ∈ [0.85, 1.35] (larger is vertigo, smaller reads as
nothing); pan ≤ 240 px/s; Ken-Burns on stills ≤ 0.04 scale/s; every move ends parked at the focus the
composition demands.

**Transitions are declared in `SCENE_TRANSITIONS` in `timing.py` and baked into the head of the scene, without
changing its length** -- audio and picture cannot drift. Hard cut is the default (80% of scenes); cross
dissolve 0.3 s for replacing elements inside one scene; dip to black 0.4 s (0.25 + 0.15) for chapter
switches; push-in 0.8 s for whole → part. Forbidden: flips, cubes, light effects, particles, glitch, zoom
blur. **A blink is not a transition** (measured, `vs flash` reports `blinks:`): a dip through black between
two shots of one scene at our 0.5 s windows reads as the picture knocking itself over -- kite-and-knot and
lantern-river each had two blinks (whole-frame excursions of 60%/42% at a legal rate, both from
`transition: "fade_black"` between two bright shots; the films that dissolve everywhere peak at 3.0%/5.0%).
Dissolve for continuity; keep `fade_black` for a real editorial beat and give it **≥ 1.2 s** (each leg ≥ 0.6
s, so the excursion stops being a flash).

**Sync with narration**: the keyword lands → the element appears at the same moment or 0.15 s earlier, never
later; one cue = one semantic unit, animation start/stop within ±0.1 s of the cue; scene cuts sit on breath
points, never mid-sentence. Formula animation: substitution fades old out (`ease`, 0.25 s) → new in
(`ease_out`, 0.3 s) with no gap; transformations reveal term by term, 0.1 s stagger; formula movement uses
`ease_in_out`, travel ≤ 400px (beyond that, cut); no rotating formulas, no 3D flips. Screen-recording motion:
mouse follows a real trajectory (`ease_in_out`, distance/1200 + 0.2 s); click is an expanding circle 0.25 s,
radius 12→28, alpha 180→0; scrolling 0.6 s per screen, eased at both ends; jump cuts compress waiting (drop any loading gap > 1.5 s).

**Grain, vignette, glow** (`motion.py`): grain is luma-weighted, `0.22 + 0.78·(1−luma)^1.5`
(`core/motion.py:467`), because noise is the only thing the encoder truly pays for -- the same 3 s of
paper-plate footage at crf 18: no grain 1.06 Mbps → 0.006 gives 1.78 → 0.010 gives 1.92 → 0.016 gives
**18.84 Mbps** uniform, but 2.93 Mbps luma-weighted (6.4×); and film grain lives in the shadows -- scattered
over a bright picture it does not look cinematic, it looks dirty. `amount` is a budget knob, shipping values
**0.008–0.010** (0.010×5, 0.008×1 across the corpus); do not push it up. Tiles are pre-generated and indexed
by time, `int(t * 24.0) % frames` (frames=8) -- grain swaps tile 24 times per second, the film cadence; in a
60 fps film the same tile repeats 2–3 frames, **that is correct**, do not "helpfully" switch to a per-frame
index (brand-new noise every frame, the encoder pays frame after frame). With `clump > 1`, generate at
1/clump resolution and upscale BILINEAR -- per-pixel noise at 1080p is digital noise, not film; `clump` is
scaled by `SCALE` once -- it is a size in design pixels, and a 4K master must keep it. Vignette presses only
the corners: dark scenes 0.24–0.28, bright 0.16. `glow` intensity ≤ 1.0 -- additive bloom, not a neon outline.

**Frame rate is a per-film declaration** (`spec.json`'s `fps`, floor `MIN_FPS = 30`, engine default 30):
`bin/vs.py::apply_project_spec` translates it to `VS_FPS`/`VS_RENDER_SCALE` and every gate runs on the number
that shipped -- preflight once fell back to 30 on wagon-wheel's declared 60 and printed `! spec.json declares
fps 60, the engine uses 30`: that was checking a different film. Every animation duration divides evenly into
this film's frame rate (0.2s = 6 frames at 30, 12 at 60); 0.13s/0.37s are forbidden (judder). Only films
about sampling itself need 60 fps -- doubling frame rate doubles frame count, render time and bitrate; it is not free.

**Persistent oscillation**: Apple HIG warns against back-and-forth at ~0.2 Hz. `motion.breathe()` defaults
`period=8.5s` (0.118 Hz); it used to be 5.2s = 0.192 Hz, landing exactly on that line (recorded at
`core/motion.py:130`). Hold ≥ 8 s and do not dial the default back; if it needs to be faster, make it a
one-shot ease instead of an oscillation. 3b1b's own `AnimatedBoundary` runs 0.25 Hz -- his film, his framing,
not a safe value to copy.
