# Composition specification

> Goal: **understood at a glance**. No viewer should spend more than 0.5 seconds on any single frame looking for "where is the subject".

---

## 1. Safe area (1920×1080 design space)

The engine constants are authoritative (`vslib.DESIGN_SAFE_*` / `CONTENT_SAFE_*` / `SUBTITLE_SAFE_*`):

```
side margin      = 48     content must not cross into it
body safe top    = 64
body safe bottom = 820    ← the floor for the body content, not for the frame
subtitle band    = y ∈ [840, 1080]
```

Every body element must fall inside [48, 64] – [1872, 820]; no non-subtitle pixel is allowed inside the subtitle band.

Why not broadcast title-safe 5% (= 96px on all four sides, bottom down to 984): those numbers are for **live-action footage**,
where the subtitle sits outside the bottom edge of the picture. The films here are graphics-first with burned-in subtitles, and the subtitle band eats
22% of the lower frame, so the body floor must be raised to 820; left/right are instead loosened to 48 — graphic composition (number lines, tables, coordinate systems)
needs horizontal room, and forcing it into a 96 margin leaves only 1728 of a 1920-wide frame usable; measured, tables and
waveforms get squeezed past legibility. **Strict vertically (giving way to subtitles), generous horizontally (giving way to the graphics)** —
that is the single deviation from the broadcast spec; everything else follows title-safe.

If a scene contains a body label at `y > 820`, **preflight's E gate** fails it outright
(`core/preflight.py:299`, measured catching wagon-wheel's `sixty t=5.8: bbox bottom 850 > 820`);
`content_bboxes()` reports design pixels, so do not multiply by a scale factor inside the scene. `vs layoutcheck` measures
something else (whether labels are centred, whether containers hug, whether the type is too small); run both.

## 2. Single-focus law

**Every frame must have exactly one and only one visual focus.** How to judge: shrink the frame to 96px wide — can you point at the subject at a glance?

Techniques, in order of priority:
1. **Lightness contrast** — subject bright, everything else dark (most effective)
2. **Size** — subject occupies 25%–45% of the frame
3. **Saturation** — subject carries colour, the rest is desaturated
4. **Whitespace** — keep at least 30% of the subject's width empty around it

**Never** use two techniques at once to emphasise two different elements. If you must compare two objects, tell them apart by **colour** rather than bolding both / enlarging both.

## 3. Whitespace

- Content **must not fill** the content area. Ideal occupancy: **55%–70%**.
- The four margins need not be equal, but they **must not cross the four numbers of §1** (left/right 48, top 64, bottom 820).
  This place used to say "minimum edge margin ≥ 96px", which contradicted §1's 48 outright — 96 is broadcast title-safe's
  equal distance on all four sides; this engine deliberately tightens only vertically and loosens horizontally, so the horizontal margin is 48.
- Whitespace around a text block ≥ font size × 0.8.

## 4. Balance

- Subject centred by default (x=960).
- When off-centre, use the **rule of thirds**: x ∈ {640, 1280} or y ∈ {360, 720}.
- If one side of the frame carries a heavy element, the other side needs a **visual counterweight** (a smaller secondary element or a text block), or the frame "tips over".

## 4.5 Container hugging and column alignment

1. **Containers hug their content.** A chat bubble is exactly the size of that message; panel width = label + spacing + formula +
   equal padding on all four sides (`hug`). Reason: three words parked inside a fixed rectangle read as
   **an unfilled form field**, and the viewer goes looking for that field instead of looking at the content.
2. **Lists share edges.** A row of chips/pills gives every item the same width (`hug(..., min_w=<the widest one>)`);
   two columns (label column + content column) left-align each column on one shared x, then centre the whole block
   using **the widest row**. Reason: centring row by row turns the left edge into a sawtooth and the two blocks look like they have nothing to do with each other.
3. **Pairs share width.** When two rows are laid out side by side as a pair, both rectangles take the width of the wider one.
   Reason: a pair should have one outline; when the widths differ the viewer reads two separate annotations.

## 5. Layering

```
L0  background (still)
L1  grid / coordinate system / guide structure (alpha ≤ 60)
L2  secondary objects (alpha ≤ 170)
L3  the subject (alpha 255)
L4  focus annotations (arrows, highlight rings, accent colour)
L5  captions (alpha 255; separation comes from the plate -- see subtitle.md §4)
```

Adjacent layers must differ by a recognisable lightness/opacity step of **≥ 25%**, otherwise the hierarchy collapses.

## 6. Information density

| Scene | Per-frame information cap |
|---|---|
| Cover | 1 title + 1 subtitle line |
| Explainer frame | 1 subject + ≤ 3 annotations |
| Formula frame | 1 main formula + ≤ 1 note |
| List frame | ≤ 4 items, ≤ 12 characters each |
| Screen-recording frame | 1 interaction focus (highlight ring / cursor) |

**Over the cap means split it across frames.** Rather spend 3 extra seconds than cram one frame full.

## 7. Formula composition (academic video)

- Formulae **horizontally centred**, vertical position y ∈ [380, 560] (the visual centre sits slightly high, leaving room for the subtitles).
- Formula height: single line **120–180px**; multi-line aligns on the equals sign (`&=`).
- The **structural** gap between formula and subtitle is only 820→830.7, about **11px** (content floor to the top of the two-line subtitle
  panel), and the gate defends only this floor. If you want the 140px kind of breathing room, you must draw the formula higher yourself —
  **no gate checks 140px** (see subtitle.md §7).
- The **part currently under discussion** in a formula is highlighted with the semantic colour (yellow); the rest stays `#eef3f8`.
- Derivations appear line by line; lines already shown drop to alpha 90, the current line 255.
- **Never** stretch a formula as an image (it must be re-rendered with dvipng, see `workflows/academic.md`).

## 8. Screen-recording composition (software demo)

- The demoed window should be **maximised or centred**, window margin ≤ 120px.
- Dim the non-focus regions with a mask (black at alpha 120) and highlight the focus area.
- The cursor must have **visual emphasis** (an expanding ring on click).
- To show a full screen of complex UI, use a **local zoom** (scale 2.0 + pan) rather than shrinking the whole frame.

## 9. Story / picture-book composition

- Subject occupies **30%–50%** of the frame, placed off-centre (rule of thirds).
- Desaturate the background elements and lower their contrast (to open up depth).
- Keep **≥ 1 flat large colour block** per frame (sky/ground/wall) so the frame never fills up with detail.
- There must be a lightness gap of **≥ 30%** between the character/subject and the background.

## 10. Self-check list

- [ ] one focus per frame (thumbnail test passes)
- [ ] content inside the safe area
- [ ] occupancy 55%–70%, not filled
- [ ] layer lightness gap ≥ 25%
- [ ] information density not over the cap
- [ ] body text never crosses the y=820 floor (the E gate blocks it); the breathing room between formula and subtitle is typeset by you, not granted by a gate
- [ ] screen recordings have focus emphasis
- [ ] containers hug their content (no "three words inside a fixed rectangle")
- [ ] lists share edges: chips equal width, two columns one shared left edge, whole block centred by the widest row
