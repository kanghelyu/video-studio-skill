# Code Contract (vslib)

> What `scaffold.py` puts in a project is a **live link**: `vslib.py` / `latex.py` /
> `motion.py` load the engine from the workspace `~/.workbuddy/video-studio/core/` first
> and fall back to the `_frozen_*.py` next to them only when the workspace is gone.
> **Do not** copy engine code into a project -- copy it once and that project is still on
> the old engine after the engine gets fixed (both the typography and the animation
> rewrites tripped on exactly this).
> Dependencies: `numpy` + `Pillow` (`fontTools` only for the glyph audit; `latex.py`
> additionally needs TeX).

---

## 0. Canvas constants: design space vs output space

**Scene code always writes design pixels (the 1920x1080 set of numbers)**. Output canvas =
design × `SCALE`, and `SCALE` comes from `VS_RENDER_SCALE` (default 2 → native 4K); scene
code must not know about it.

```python
DESIGN_W, DESIGN_H = 1920, 1080     # the design space, never changes
SCALE     = vslib.SCALE             # output multiplier (1=1080p, 2=4K)
FRAME_W, FRAME_H = 3840, 2160       # output canvas = DESIGN * SCALE
MIN_FPS   = 30                      # frame-rate floor; FPS = max(30, VS_FPS)
S(v)      -> v * SCALE              # design -> output (scalar or tuple)
to_design(v)                        # output -> design (for reading back)

CONTENT_SAFE_TOP / _BOTTOM          # output pixels (for measuring rendered frames)
DESIGN_SAFE_TOP / _BOTTOM  = 64 / 820   # design pixels (for content_bboxes)
```

Three hard rules:

1. **Paint a layer through `vslib.draw(layer)`, not `ImageDraw.Draw(layer)`.**
   `draw()` returns a wrapper that scales coordinates and line widths by `SCALE`, so
   `(110, 96)`, `width=6` and `radius=22` are written in design space and painted in
   output space. Using the wrong one pastes a 1080p composition into the top-left
   corner of a 4K canvas.
   (Only the sequence arguments and the line-width whitelist are scaled; `arc` angles,
   colours and font objects pass through untouched.)
2. **All text goes through FontBook**: `_Face.font(size)` takes the glyph at `S(size)`
   internally, so `book.length(...)` and `textbbox` return **output pixels**.
   To compare against a design number, call `to_design()` first.
3. **`content_bboxes()` keeps returning design pixels**, and the gates judge against the
   design margins.

```python
SUB_SIZE_ZH = 64    SUB_SIZE_EN = 62
SUB_BOTTOM  = 70    SUB_MAX_W = 1306    SUB_FADE = 0.16
```
(the **final** size / plate / role are set by `SubStyle.line(<line>, <palette>)` -- its two
arguments are the production line and the palette; see §6; `subtitle_layer` converts these
design numbers into output space before typesetting. `aesthetics/subtitle.md` is the
**spec owner** for these numbers -- 1306 is 68% of the frame width, and the old
54/56 with `SUB_MAX_W 1560` (81%) inked under the 5.5% legibility floor.)

**Picture elements may not enter the subtitle band; body copy may not cross the safe
frame.** The screen-recording line is the exception: it delivers the size the display was
really captured at, with no faked 4K (see `references/pipeline.md`).

## 0.5 The two things every scene module must declare

```python
PALETTE_NAME = "midnight"   # midnight | paper | slate
SUB_LINE     = "math"       # math | academic | demo | story | explainer | product
```

The renderer picks the subtitle ink and plate from `PALETTE_NAME`; undeclared, it silently
treats the film as midnight, and white ink lands on the picture-book page (measured
contrast 1.31:1). Rendering now **measures the frame** and swaps the ink by itself while
printing `! subtitle swapped` -- that warning means come back and add the declaration; it is
not something to ignore.
The story line (`canvas.py`) writes `palette` / `line` at the top level of `shots.json`,
and `as_module()` turns them into these two declarations.

## 1. Palette

```python
from vslib import palette, THEME
THEME = palette("midnight")   # midnight | paper | slate
```
Palette keys: `bg bg2 panel panel_edge grid axis white muted dim
red blue yellow green cyan orange violet ink`

**One palette per project, never mix them. Colour carries semantics, never decoration.**

## 2. Font roles (the only way to get a face)

```python
book = FontBook()
book.font(size, role="body", weight="semibold")
book.draw(d, xy, text, size, fill, anchor="mm", role="title", weight="bold")
book.length(text, size, role="body")
book.ink(text, size, role="body")   # the ink box, output pixels (see §2.5)
book.missing(chars)          # missing-glyph check, used by preflight gate F
```

| role | use | primary face |
|---|---|---|
| `display` | titles, hero numbers | Smiley Sans / Inter XB |
| `body` | body copy, labels | Noto Sans SC 450 / Inter Medium |
| `body-bold` | emphasised body copy | Noto Sans SC 700 / Inter SemiBold |
| `serif` | story body text | Noto Serif SC 500 |
| `serif-bold` | story titles | Noto Serif SC 800 |
| `mono` | code, terminal | JetBrains Mono Medium |

weight: `regular medium demibold semibold bold black`

`book.draw` takes Pillow's two-character `anchor` (`mm` `mt` `lm` `rm` `mb`…).
The vertical `t` / `m` / `b` anchors sit on the **ink**, not on font metrics (§2.5).
**Per-glyph fallback** is always on: a glyph the face lacks is drawn by the next face in
the chain, so no tofu box is left behind.

## 2.5 Placement: by the ink box, not by the em box

The rectangle the letters really occupy (the ink box) is smaller than the em box and
asymmetric top to bottom. Centring a rectangle computed from font metrics
(`height = size * 1.75` and friends) inside a container leaves the text sitting **high**:
measured on this machine at about **0.35 × the font size**, in Chinese as well
as in Latin (measured: 9 of 9 text-in-container call sites sat 12.5–44.5 design
px off centre — the rationale and numbers live in `references/qc-gates.md`,
Gate F3).

**Two hard rules: build the container from the ink (`hug`), place the label on the ink
(`blit` / `ink_anchor`).** Sizing a container from font metrics is **forbidden**, centring
an em-box sprite is **forbidden**, hand-rolling a text sprite with `Image.new` +
`textbbox` + `paste` is **forbidden**.

```python
from vslib import text_sprite, hug, blit, blit_ink, ink_anchor

tag = text_sprite(BOOK, "行列式", 34, THEME["muted"], "prose")  # -> TextSprite
box = hug(tag, 26, 13, center=(cx, cy))   # container hugging the ink, even padding, design pixels
panel(d, box, fill=THEME["panel"], edge=THEME["panel_edge"])
blit(img, tag, (cx, cy), "mm")            # pasted in design pixels, anchored on the ink
```

Every part the engine provides:

```
FontBook.ink(s, size, role, weight)   -> the ink box, relative to the point that
                                         draw(anchor="lt") is given, output pixels;
                                         the empty string returns None
FontBook.draw(..., ink_anchored=True) -> on by default: the vertical anchors t/m/b place the
                                         top/centre/bottom of the ink at the given y; the
                                         baseline anchor "s" is unaffected;
                                         only ink_anchored=False restores the old metric behaviour
text_sprite(book, s, size, fill, role, weight,
            bleed=14, halo=0, halo_color=..., shadow=None)
                        -> TextSprite: cropped to the ink plus a transparent bleed on all four
                           sides (so blur/wipe/fade have room to travel), carrying
                           .ink .ink_w .ink_h .advance .label,
                           .with_img() / .scaled() / .tint() transform the pixels and **keep the geometry**
ink_anchor(spr, xy, anchor) -> the paste position that lands that anchor of the ink box on xy (output pixels)
blit(dst, spr, xy, anchor)  -> the design-pixel entry point; scene code uses this one
blit_ink(dst, spr, xy, anchor) -> the output-pixel entry point, for old scenes that already
                                  compute their coordinates in frame pixels
hug(spr, pad_x, pad_y, min_w=0, min_h=0, center=None)
                        -> a container box that hugs this label with optically even padding,
                           design pixels in and out; min_w makes a row of chips share one width
```

To pass an effect, use `.with_img(<effect>(spr.img))`, where `<effect>` is the effect applied to the
sprite; never let it fall back to a bare `Image` (`_mo()` in `samples/euler/scene.py` is
written that way). This standard is enforced by the **F3 optical centring gate** of `vs qc`
(preflight prints `F3. optical centring`); run it alone with
`vs layoutcheck --project .` (see `references/qc-gates.md`).

### 2.1 Translucent fills have exactly one spelling: `vslib.over(base, col, alpha)`

The canvas is **RGB**, there is no alpha channel. `d.rectangle(box, fill=(r,g,b,60))` does
not turn anything pale -- Pillow throws away the 4th component and paints it **solid**
(measured: the "dimmed" guide lines in attention-viz appeared on screen at full weight).
`vslib.draw()` now rejects that spelling on the spot and points at `over()`.

```python
over(BG2, BLUE, 60)      # -> a blended RGB triple; alpha accepted as 0..255 or 0..1
```

For real per-pixel alpha (overlay, mask, fade in/out) go through
`blit(dst, rgba_layer, xy, anchor)`, not a fourth component stuffed into `fill=`.

## 3. Easing and segmentation

```python
clamp01(t)
ease(t)           # cubic in-out, the general one
ease_out(t)       # first choice for entrances
ease_in_out(t)    # camera / translation
ease_back(t, s)   # overshoot; ≤3 times in a whole film
seg(t, t0, t1, fn=ease)   -> 0..1
lerp(a, b, u)
hold(t, t0)       # t>=t0 -> 1
pulse(t, hz, lo, hi)
fade_alpha(t, dur, fin=0.25, fout=0.35)
```

**No linear motion** (the only exceptions: a progress bar and a scan line).
Every duration must divide evenly into the frame rate: 0.2/0.25/0.35/0.5/0.7/1.0/1.4/2.0 s.

## 4. Camera Cam (data coordinates → pixels)

```python
cam = Cam(screen=(120, 96, 1720, 800))       # the screen rectangle
cam.fit(-0.12, 1.12, -0.10, 1.10)            # the data viewport
cam.p((x, y))          -> (px, py)   a single point
cam.pts([...])         -> [(px,py)]  a point list
cam.poly([...])        -> [(px,py)]  a polygon
cam.L(0.5)             -> the pixel length of data length 0.5
cam.scale              -> the current zoom
```

**Maths coordinates always map through Cam; never hand-write a pixel conversion in scene code.**

## 5. Primitives

```python
panel(d, box, fill=None, edge=None, radius=22, width=2)
arrow(d, p0, p1, fill, width=6, head=18)
soft_shadow(img, box, radius=26, alpha=90, ...)
bbox_of(points) -> (x0, y0, x1, y1)
```

## 6. Line breaking and subtitles

```python
from vslib import wrap_text, SubStyle, subtitle_layer, has_cjk

lines = wrap_text(text, book, size, max_w, role="body")   # obeys the kinsoku rules; one line when it fits (rules in aesthetics/subtitle.md)

style = SubStyle()          # size_zh/size_en/plate_alpha/bottom/max_w/fade/role/weight
style.plate_alpha = 0       # drop the plate when the picture is clean
rgb, mask = subtitle_layer("字幕文本", book, style)
# rgb: the full frame in RGB; mask: the alpha channel (the renderer multiplies per frame for the edge fade)
```

What `subtitle_layer` already does internally:
- the size chosen by the production-line preset (`SubStyle.line`, 64 / 62;
  `aesthetics/subtitle.md` §1 owns the numbers)
- at most two lines (a third line is merged in, with an ellipsis)
- plate + hairline shadow
- centred anchoring

## 7. Formulas (**must go through LaTeX**)

```python
from vslib import draw_formula
w, h = draw_formula(img, (960, 470), r"e^{i\pi}+1=0",
                    height=150, color="#f7c948", anchor="mm", dpi=600)
```
- calls `latex.render_png` internally (latex → dvipng, cached)
- `height` = the ink height of the glyphs (px); the width follows proportionally
- `color` accepts `#rrggbb` or a palette key name
- multicolour formulas: `\textcolor{vsyellow}{...}\textcolor{vsblue}{...}`

Calling the layer underneath directly:
```python
from latex import render_png, measure
png   = render_png(r"\int_0^1 x^2 dx = \frac13", color="#eef3f8", dpi=600)
w, h  = measure(r"E=mc^2", dpi=600)
```

**Never** draw a formula with `ImageDraw.text`, and never stretch a small raster.

### 7.1 No Chinese inside a formula

`\text{面积}` does not compile on this chain (latex→dvipng has no CJK package), and even
switching to xelatex+xeCJK would produce a face that is not the one the rest of the
picture uses. So `latex.render_png` now **refuses outright** any formula containing Han
characters and states the remedy.

Hand Chinese to FontBook and maths to TeX, and let `formula_line` set them on the same
centre line:

```python
from vslib import formula_line, formula_line_at
im = formula_line("面积放大 $|\\det A|$ 倍", size=56, color=WHITE, role="prose")
formula_line_at(img, (960, 168), "面积放大 $|\\det A|$ 倍", anchor="mm",
                size=56, color=WHITE, role="prose")
```

`math_scale=1.25` is not a taste call, it is measured: dvipng's tight box includes the
delimiters, so of the 83px ink box of `|det A|` the letters take only 50px, and matching
the Chinese 1:1 would make the maths a size too small.

### 7.2 A numeric readout belongs on the object it measures

A `tag()` -- "a number floating in the corner" -- is decoration. Run the readout to the
shape it describes with a leader line (see `samples/linear-det/scene.py`), or the viewer
cannot tell where the number came from.

## 8. Subtitle timeline

```python
from vslib import Cue, parse_srt, write_srt
cues = parse_srt("narration.srt")   # [Cue(index, start, end, text)]
write_srt(cues, "out.srt")
```
Cue constraints: dwell ∈ [0.6, 7.0]s (cards containing formulas ≤ 9.0s), gap
≥ 0.4s between adjacent cues (or fully continuous), no overlap.
Chinese ≤ 9 characters/second, Latin ≤ 17 characters/second.
(`aesthetics/subtitle.md` §2 is the spec owner and holds the measured reasons.)

## 9. Commands and probing

```python
from vslib import run, probe_duration, read_wav, write_wav
run(["ffmpeg", ...], quiet=True) -> str
probe_duration("a.mp4") -> float
read_wav(p) -> (np.ndarray, sample_rate)
write_wav(p, x, sr)
```

## 10. Project skeleton

```
<project>/
  scene.py             # the only animation code you write
  scene_timings.json   # scene durations
  narration.srt        # subtitles
  meta.json            # project metadata (a dict; the gates refuse it as a cue manifest)
  voice/               # per-cue audio + meta.json, with the block takes under voice/blocks/
  frames/              # rendered frames
  subs/                # caption cards
  video.mp4  final.mp4
  qc/                  # quality reports
```

## 11. Compatibility aliases

The names old projects imported from `manim_lib` still work:
`THEME`, `SUB_SIZE`, `SUB_MAX_W`, `FontBook`, `parse_srt`, `panel`,
`read_wav`, `write_wav`, `probe_duration`, `run`.
New code uses `vslib` only.
