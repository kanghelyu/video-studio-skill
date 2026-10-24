# Color specification

> Goal: **restrained richness**. The core of 3b1b is not "pretty gradients" but
> **a very low-saturation background + very high-legibility semantic colours**.
> One throughline: the background is always quiet, the colours always mean something.

---

## 1. Palettes (vslib.PALETTES — every number below is a measured value from `palette()`)

| Name | Use for | Background | Panel | Primary text | Semantic colours |
|---|---|---|---|---|---|
| `midnight` | **default**, math/academic | `#0c1422` → `#101b2c` | `#121f31` (edge `#36485d`) | `#eef3f8` | yellow `#f7c948` / blue `#5494eb` / green `#4cc286` / red `#eb5c5c` / purple `#a882eb` / cyan `#50cbd6` / orange `#f29648` |
| `paper` | bright/story/commercial | `#f7f2e8` → `#f0e9db` | `#fffcf5` (edge `#d6cab6`) | `#383028` (white is `#ffffff`) | blue `#426e9e` / brick red `#c44a3f` / green `#568c5c` / yellow `#d89e2a` / purple `#8060a8` |
| `slate` | neutral grey-blue, software demos/data | `#161a20` → `#1c2129` | `#222832` (edge `#424c5c`) | `#f0f4fa` | yellow `#facc58` / blue `#609cf4` / green `#58c88c` / red `#f06060` / purple `#b08cf0` |

Support colours (present in all three palettes): `muted` / `dim` / `axis` / `grid` — annotation hierarchy is built with them, not by altering the semantic colours.

> **This table used to be made up**: the body text said `#0e1116`, green `#5fc98a`, red `#ef6f6f`, purple `#a78bfa`,
> paper ground `#f7f5f0` / text `#1a1d21` / deep blue `#2b5f9e` / brick red `#c0503c` —
> in midnight only white, yellow and blue matched, all four paper numbers were wrong, and slate was not written at all.
> An agent that looked up "the green of midnight" in the docs got a different colour, and "one colour, one meaning" broke on the spot.
> These numbers are now printed from `palette()` and cross-checked (the C\* algorithm is in §5).

**Only these three are real names in the engine.** The two rows below are **proposals that are not implemented** — putting them in a project raises
`KeyError` outright (`vslib.palette()` now errors and lists the existing names instead of silently falling back to midnight;
a silent fallback means "asked for a dark ground, got some other palette" and still passes all green):

| Proposed name | Use for | Background | Primary text | Semantic colours |
|---|---|---|---|---|
| `chalk` | teaching / blackboard feel | `#1c1f24` | `#f2efe9` | chalk white + low-saturation chalk colours |
| `ink` | minimal / literary | `#101215` | `#e8e6e1` | warm white + a single accent colour |

**Selection principles**
- Academic/math → `midnight` (a dark ground gives glowing formulae depth)
- Software demo → `midnight` or `slate`/`paper` (depends on how light or dark the demoed app itself is; **you must keep a clear lightness gap from the demoed UI**)
- Story/picture book → `paper`, or a custom palette keyed to the dominant colour of the artwork
- One palette per video; **never switch mid-film**

## 2. Background laws

1. Background lightness must land in **L\* ∈ [6, 22]** (dark) or **[88, 96]** (light). Mid grey (L\*≈50) is the ugliest possible background.
   Measured engine grounds: midnight `#0c1422`→`#101b2c` = **L\* 6.3 → 9.6** (this rule used to read [8,22],
   and the engine's own default ground failed it first); slate 9.1 → 12.6; paper 95.6 → 92.5.
2. On dark grounds use a **very light radial/linear gradient** (lightness difference between the two ends ≤ 6); never a large-area high-saturation gradient.
3. Never put background texture, noise, or grid (unless the grid is the teaching content itself).
4. Never put decorative shapes in the background (light blobs, particles, blurred circles) to "fill the frame". Emptiness is fullness.

## 3. Semantic colour assignment (not free to change)

Within one video, **one colour = one meaning**, consistent from start to finish:

```
(the measured midnight values; change the names with the palette, never the meanings)
yellow #f7c948  → the emphasised object / the protagonist / the current focus
blue   #5494eb  → structure, guide lines, secondary objects
green  #4cc286  → correct, converging, holds, positive quantity
red    #eb5c5c  → wrong, diverging, counterexample, negation
purple #a882eb  → abstract concept, mapping, transformation
cyan   #50cbd6  / orange #f29648  → only when yellow/blue/green/red/purple do not add up to
                                   enough colours; one colour, one meaning still holds
grey   muted #a8b6c6 / dim #515f71  → secondary note / an object that has faded out
```

**Never** assign different colours to neighbouring elements because it looks nicer. Colour is meaning, not decoration.

## 4. Contrast (must pass)

- **Body text / subtitles**: contrast ≥ **7:1** (WCAG AAA)
- **Large headings (≥84px)**: ≥ **4.5:1**
- **Graphic strokes vs background**: ≥ **3:1**
- Formula colour on a dark ground must be a brightened colour (`#eef3f8`); never set a whole formula in a saturated colour (it turns to mush)

**The gate enforces only 4.5:1** (the floor of `vslib.enforce_subtitle_contrast`, the same number as subgate's
`px:contrast`: p95 luma inside the glyph box, taking the worst of all visible frames of that cue).
7:1 is a typesetting target, not a shipping line — when both are written down you must say which one blocks you, or an agent will think
its own 5.2:1 subtitle is "in violation" and go and darken things for no reason.

`vs subgate --project samples/euler --video .../final.mp4` now prints the measured numbers as well
(it used to report only "every rule holds", so you could not tell whether anything had been measured): euler's ten subtitles, worst
**7.85:1**, type size 5.9%, ink height 5.5–5.6%, regions and seams all clear — this film passes even the 7:1 target.
**Judge a subtitle with this gate and nothing else**: hand-estimating contrast from luma percentiles gets it wrong (in this session a white-on-dark-panel
reading came out 4.78:1 where the gate read 7.85:1 — the difference is a sampling window you cannot see).

Verification method:
```
L = 0.2126R + 0.7152G + 0.0722B (after linearisation)
contrast = (Lmax + 0.05) / (Lmin + 0.05)
```

## 5. Saturation management

**Saturation must state which measure you mean**: HSV's S means nothing on dark colours — the midnight ground
`#0c1422` is **HSV 65%** yet looks flatter than a grey-blue, because its C\* is only 10.8.
This repo uses **CIE Lab C\*** (chroma), which is on the same scale as the eye's sense of "is there colour in this":

| Element type | C\* range | Engine measured |
|---|---|---|
| Background | **≤ 14** | midnight 10.8–13.0, paper 5.4–7.6, slate 4.8–6.1 |
| Panel / grid / guides | ≤ 18 | midnight panel 13.7 |
| Primary text | ≤ 4 | white 3.1 / 0.0 / 3.4 |
| Semantic colours (emphasis, coloured parts of a formula) | **40–70** | yellow 67.5, red 62.5, purple 60.0, blue 50.4, green 51.3 (midnight) |

The algorithm is just `L,a,b = lab(rgb); C* = hypot(a,b)`; the script sits next to the verification block in §4 and can be copied as is.
The **26-point C\* gap** between background and semantic colour is the numeric form of "quiet background, meaningful colour".

**The most common failure**: spreading `#f7c948` over a large area. Yellow area **≤ 8% of the frame**, otherwise it looks cheap immediately.

## 6. Opacity (alpha) semantics

```
255  the subject, the current focus, caption body (fully opaque; separation comes from the plate)
120  plate: demo / explainer
 78  plate: academic / math
 60  plate: story (0 on paper -- a halo instead)
 90  shadow
 60  guide lines, grid
 35  an object that has left the stage but must still leave a trace
```

Subtitle body used to be written as 132 (`vslib.SUB_ALPHA`) — 52% white text over a bright picture falls straight below
4.5:1, so the engine removed it (that dead constant along with it, see `references/code-contract.md`).
The reasoning and the measurements are in subtitle.md §4.

Fade-outs use vslib's `fade_alpha` for one shared curve; **never fade in or out with linear alpha** (it reads as mechanical).

**A shape that fades in must not use `over()` — use `vslib.fade_fill()`.** The picture layer is RGB, and `over(base, col, 0)`
returns the panel colour itself — correct as a colour, but as a shape it becomes "draw a rectangle in the background colour", wiping out content
that was already drawn. Measured on hashtable-o1 collide 22.3s: the highlighted cell used `over(BLUE, 235 * a1)` and, before a1 had come up, erased
cell 3 of the table entirely, and the chained boxes left a grey ghost at alpha 0.02. `fade_fill` returns
`None` when alpha reaches zero, and Pillow paints nothing for `fill=None` — that is the semantics of "not present yet".

The failure condition is **geometry already in place with only alpha rising from 0** (hashtable's highlight cell: full cell size, laid over the
table drawn before it). Where the width itself grows from 0 with the animation (base-rate's bar: `fill = w*frac*u`, a zero-width rectangle at u=0),
there is no erasure mark left — but do not rely on that: whenever a shape lies over other content, always use `fade_fill`.

## 7. Chinese vs Latin differences

- Chinese strokes are denser, so on a dark ground **the text colour must be brighter** (start at `#eef3f8`, never `#c8d0d8`).
- A Chinese heading set in a semantic colour needs saturation lowered by 10% (a large Chinese colour block shouts more than a Latin one).
- Latin text can carry higher saturation, because its glyphs are finer.

## 8. Self-check list

- [ ] one palette across the whole film
- [ ] background lightness not in the mid-grey zone
- [ ] no decorative background elements
- [ ] one colour, one meaning, consistent throughout
- [ ] body contrast ≥ 7:1
- [ ] accent colour area ≤ 8%
- [ ] no linear alpha fades
