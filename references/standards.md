# External standards the gates are built on

> Every threshold in this repository should be able to answer *whose number is
> this, and where is it enforced*. This file is that answer for the standards we
> took from outside, including the ones we deliberately have **not** enforced
> yet -- a parked standard is honest, a faked one is a bug waiting to be copied.

Status legend: **enforced** = a gate stops the film; **measured** = reported, not
gated; **parked** = known, not implemented.

---

## 1. Flash and photosensitivity — **enforced** (`vs flash`)

**Source.** WCAG 2.x SC 2.3.1 *Three Flashes or Below Threshold*, which for video
defers to **ITU-R BT.1702**:

- a **general flash** is a pair of opposing changes in relative luminance of
  **10 % or more of the maximum**, where the **darker state is below 0.80**
  (BT.1702 states the same thing photometrically: a change of ≥ 20 cd/m² while
  the darker image is below 160 cd/m²);
- content passes with **no more than three** general flashes in any one-second
  period;
- a **red flash** is a pair of opposing transitions involving a saturated red,
  judged in CIE 1976 (u,v) with a difference > 0.20;
- the exemption is written in angles: the flashing region must occupy no more
  than **.006 steradians within any 10-degree visual field** (25 % of that
  field) at typical viewing distance.

**What we took, and the two places the standard does not translate directly.**

| Quantity | Value used | Why |
|---|---|---|
| Luminance space | linear-light sRGB (the WCAG piecewise decode) | the cd/m² thresholds measure light; gamma luma would pass a dark-to-darker cut and flag a bright-to-brighter one |
| Flash pair | `\|ΔL\| > 0.10`, `min(L) < 0.80` | verbatim |
| Count limit | > 3 per second fails | verbatim |
| Pair speed | the pair must complete within **0.25 s** | WCAG's own clause is "each direction < 0.0125 s" — a third of a *frame* at 30 fps. Taken literally no film can ever violate it and a strobe passes. 0.25 s is the strictest reading this frame rate can express, and it still leaves a 1 s crossfade alone |
| Exempt area | strict **2.2 %**, loose **25 %** of the frame | the angle rule needs a viewing distance. At the geometry the Harding test assumes (a 34-degree subtense) 25 % of a 10-degree field is 2.2 % of the frame; 25 % of the frame is the loosest defensible reading. Between the two we say *warn*, never *safe* |

**Red flash: parked.** The palettes do carry a semantic red, so a saturated-red
strobe is possible; nobody has written the CIE 1976 test yet. Do not describe a
film as "WCAG 2.3.1 clean" — it has been tested against the general-flash half.

**What it measured on this corpus** (`160x90 @ 30 fps`):

- every delivered film passes the count rule;
- `kite-and-knot` and `lantern-river` each had two **blinks**: a whole-frame
  excursion of 60 % / 42 % of the picture at a legal rate, caused by
  `transition: "fade_black"` between two bright shots of one scene;
- `paper-boat` and `seed-winter`, which dissolve everywhere, showed no such
  excursion (largest area 3.0 % / 5.0 %).

That A/B is the reason for the craft rule below, not a matter of taste.

## 2. A blink is not a transition — **measured** (`vs flash`, `blinks:` line)

A dip through black between two shots of the same scene, at the short windows we
use (0.5 s), reads as the picture knocking itself over and standing up again.
Use `dissolve` for continuity within a scene. Keep `fade_black` for a real
editorial beat — a time or season jump — and give it a window long enough to
breathe (**≥ 1.2 s**, so each leg is ≥ 0.6 s and the excursion stops being a
flash by §1's own speed clause).

## 3. Chart honesty (Tufte) — **parked**

**Source.** Edward Tufte, *The Visual Display of Quantitative Information* (1983):
`lie factor = size of the effect shown in the graphic / size of the effect in the
data`, with the working rule that it stays inside **[0.95, 1.05]**; plus the
data-ink ratio and the standing objection to 3-D marks, truncated bar baselines
and angle/slope encodings of magnitude.

This is the same principle the corpus already enforces in words — *no number
reaches the screen that was not computed and asserted* — but the geometric half
is not measured: nothing checks that a bar twice the value is twice the height,
or that a bar chart starts at zero. Where a scene draws a chart, the honest
version of this gate is a draw-time assertion inside the chart helper (data in,
pixels out), not a pixel search afterwards.

## 4. APCA — **parked**, WCAG 2.x ratio still enforced

**Source.** The Advanced Perceptual Contrast Algorithm (the WCAG 3 draft
candidate, Myndex et al.) replaces the 2.x ratio with a perceptual `Lc` that
knows about size, weight and **polarity** — dark-on-light and light-on-dark are
not the same stimulus. Published bands: `Lc 90` preferred for fluent body text,
`Lc 75` minimum for body text, `Lc 60` for larger content text, `Lc 45` for
large/heavy display text, `Lc 30` the absolute floor.

The subtitle gate enforces **WCAG 2.x 4.5:1** on the p95 brightness inside the
glyph box, taken over every frame the caption is on screen. That ruler is blunt
(it under-demands on light-on-dark and over-demands for big display type), but
it is what every delivered film was actually judged with. Switching to `Lc`
means shipping an implementation whose output we have verified against
published vectors, then re-measuring the corpus — not editing a constant. Until
then `Lc` is a **reference**, not a gate.

## 5. Where each number lives in code

| Standard | Constant | File |
|---|---|---|
| flash pair | `DELTA_LUMA`, `DARKER_CEILING` | `core/flashcheck.py` |
| flashes per second | `MAX_FLASHES_PER_SECOND` | `core/flashcheck.py` |
| pair speed | `FLASH_PAIR_MAX_S` | `core/flashcheck.py` |
| exempt area (strict/loose) | `AREA_STRICT`, `AREA_LOOSE` | `core/flashcheck.py` |
| one excursion = one event | `MERGE_S` | `core/flashcheck.py` |
| caption contrast | `4.5` | `core/subgate.py` |
| label ink floor | `MIN_LABEL_INK_FRAC = 0.020` | `core/layoutcheck.py` |

The contract tests for the flash ruler are `core/test_flashcheck.py`: a
full-frame strobe it must fail, a 1.5 s crossfade it must ignore, a 5 % corner
strobe it must call the grey zone it is, and one scene cut it must leave alone.
