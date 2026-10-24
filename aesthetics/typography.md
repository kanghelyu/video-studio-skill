# Typography spec

> Goal: **forceful, legible, restrained.** Every character that appears on screen has to carry information, and it has to be rendered in the best available face.
> Both the Chinese and the Latin track must meet the standard; "a Chinese font that will do" is not a price worth paying.

---

## 1. The role system (vslib.ROLE_FACES)

A role is a *use*, not a font. The only basis for choosing one is: **how is this text read on this screen**. All on-screen text must go through a role; calling `ImageFont.truetype` directly is forbidden.

| Role | Use (scene) | Chinese | Latin | Note |
|---|---|---|---|---|
| `display` | cover title, chapter cards, digits as the subject | 得意黑 Smiley Sans | Playfair Display 800 | poster-grade weight, few appearances per film |
| `title-serif` | academic/paper-feel headings (theorem names, chapters) | 思源宋体 900 | Playfair Display 700 | same serif temperament as the LaTeX formulas |
| `brush` | picture book, story, inscriptions, emotional landing | 马善政毛笔楷书 | Fraunces 700 | paper line only; ≤ 1 place per screen |
| `prose` | **narration captions**, quotations, running text | 霞鹜文楷 | Source Serif 4 550 | what the audience reads most; it must look human |
| `prose-bold` | the key conclusion inside a caption | 思源宋体 700 | Source Serif 4 700 | WenKai has no bold axis -- change family, do not stroke |
| `prose-en` | English-only narration captions | — | Source Serif 4 550 | |
| `serif` | secondary print, figure notes, sources | 思源宋体 500 | Source Serif 4 450 | |
| `body` | dense technical annotation, terminal/code plates | 思源黑体 480–500 | Inter Medium | sans is allowed **only here** |
| `mono` | code, paths, shortcuts, logs | 思源黑体 (glyph fallback) | JetBrains Mono | |

Aliases (older projects and documents may keep using them): `title→display`, `accent→display`, `heading→body-bold`, `caption→serif`, `subtitle/narration/quote→prose`, `code/terminal→mono`, `story→brush`.

### 1.1 Why these faces

- **得意黑 (Smiley Sans)**: designed by 陈德明; the steadiest combination of counter shape and centre of gravity among Chinese poster heitis. As a title it has weight without any stroke outline.
- **思源宋体 900 / 霞鹜文楷 (LXGW WenKai, SIL OFL)**: WenKai is the benchmark for "has brush entry and exit without losing legibility" -- horizontals and verticals carry their starts and stops, dots answer each other -- which dissolves the "computer-made" feel by itself. Source Han Serif 900 supplies the academic weight.
- **马善政毛笔楷书 (Ma Shan Zheng)**: real brush pressure lifts and falls; used for the story line and inscriptions. It lacks Greek letters and maths symbols, so it is **forbidden** beside a formula.
- **Playfair Display / Source Serif 4 / Fraunces**: high-contrast Latin serifs, the recognised editorial choices; Playfair takes the display face, Source Serif the body (large x-height, aligned figures), Fraunces the story line's Latin.
- **Inter is demoted**: it is an interface font; as a video title or narration it *is* the computer-made feel. It stays only in `body` (dense technical annotation).
- **微软雅黑 / 宋体 are a last resort**: seeing them as the workhorse in `face_report()` is a missing-font signal. Install the file instead of settling.

### 1.2 Mixed-script rules (enforced by the engine)

`FontBook.runs()` dispatches **per character**: the face labelled `zh:` serves Han characters and Chinese punctuation only, `lat:` serves Latin and Greek only. Digits and ASCII symbols **follow the neighbouring letters** -- so in `e^{iπ} 旋转` the braces belong to Playfair and are not cut off by a hei ti.

Dispatch decides *which face*, not *which line*: Pillow aligns every run by the **top of its own em box**, and the Chinese and Latin em boxes are not the same height. Measured on sorting-lower-bound's table header: the `n` of `n 阶乘` sits 4.3 design pixels above the `h` of the neighbouring `h 至少` -- same role, same size, one string per cell, only because `n` is an x-height letter and `h` has an ascender. So **a line has one baseline**: `FontBook.ink/draw` sets the baseline from the first run's ascent and every other run lands on it with `"ls"`. The contract is `core/test_typography.py::test_latin_sits_on_the_cjk_baseline` (at size 48 the Latin ink bottom sits 9 output pixels from the Han ink bottom, ±4; Han ink already crosses the Latin baseline a little).

### 1.3 Weight

- Variable fonts (Source Han, Playfair, Source Serif, Fraunces): drive the real `wght` axis; `weight="bold"` = 700 on the axis.
- Single-weight brush/kai faces: **never synthesise bold** (a stroke fills in the brush tip -- the ugliest failure mode for Chinese headings). If it must be heavier, change role (`prose` → `prose-bold`).
- Self-check: `FontBook.face_report(role, weight)` prints the file and axis value actually resolved.
- Specimen: `python core/typesheet.py --out work/typesheet.png` prints every role plus caption cards on both plates. Look at it before starting work.

**Rules**
1. At most **3 font roles per screen**. Title + body + emphasis is already the limit; more is always messy.
2. One role keeps one weight throughout a video; never alternate thick and thin.
3. No fake bold for Chinese (Pillow's `stroke_width` simulation). Use a real weight file or a variable axis.
4. Use U+2009 THIN SPACE between a digit and its unit (`\,` in TeX), and add a 0.12em gap between Chinese and digits.

## 2. The type ladder (based on 1920×1080)

**One ladder only: `vslib.TYPE_LADDER`** (design pixels, at least 1.25 apart between rungs)

```
34   44   56   70   88   110   138
```

| Rung | Use |
|---|---|
| 34 | caption: figure notes, sources, axis ticks, numbers inside cells -- also the smallest rung the ink floor allows |
| 44 | body: bullet points, expanded expressions |
| 56 | heading: section titles, chart axis names |
| 70 / 88 | title: a scene's main heading |
| 110 / 138 | display: cover and chapter cards only, ≤ 3 times per film |

The ladder starts at 34 not because 28 looks bad in Chinese but because there is no place below it: `34/28 = 1.21` is itself a timid step (`test_type_ladder_is_a_ladder` caught exactly the rung I had written myself).

**Take a rung with `vslib.type_px(n)` instead of typing numbers.** Measured over 32 finished films: 66 pairs of sizes within 1.10x of each other (22/24/26, 34/36/38, 44/46/48) -- the trace of adjusting by 2 px by feel. Two sizes in the same frame whose ratio is <1.10 FAIL outright; between 1.10 and 1.25 the gate prints a `!`.

**On-screen type has an ink-height floor and the gate judges it**: `layoutcheck.MIN_LABEL_INK_FRAC = 0.020` -- any picture label (including formulas laid out by `draw_formula`, where a multi-line `aligned` counts as a **single** line's ink) must ink at least 2.0% of frame height (21.6 design pixels on the 1080 basis). Measured: a 26px Latin tick inks only 19px (1.8%) and reads as texture rather than as a number on a 4K print; 34px is enough. The old ladder's 28–34 band was therefore raised to 34–40. The caption band has its own standard (5.5%). This floor used to **apply only to labels placed by their mid point**: `_pair()` skipped labels anchored at a corner (`lt/rb`), so every dense chart annotation walked around it (conv-step's kernel weights at 22px, inking 16, and not one row reported). Corner-anchored labels now go through the size gate as well -- only the centring gate still ignores them.

**`vs layoutcheck` now judges five things** (the same source as preflight's F3; any failure is a FAIL): the label's optical centring inside its container, whether the container grew with its content, the ink-height floor, **whether two labels' ink boxes overlap each other** (`_clash_pairs`: an intersection larger than 6% of the smaller box is a `clash`, and the report names both labels and the intersection point), and **the type ladder**. Besides the fixed 10%/50%/90% points, F3 also samples the **midpoint of every animation window** recorded by gate D (capped per scene at `preflight.MAX_TRANSIT_SAMPLES = 8`): occlusion and overlapping type while a plate is moving appear only in those middle frames, and the three fixed points cannot see them (conv-step slide's '1' and '-2' sharing 16 design px was caught at 50%). Note that this last check **cannot detect** the crowding where leader lines push a pile of small labels into one quadrant -- measured in modular-clock's congruence scene, the two closest label pairs gapped -1.8px / 42.5px: the eye reads it as crowded while the ink boxes never touch. Region density is a metric with no trustworthy threshold yet; do not pass a gap threshold off as one (measurement script: `work/audit/clash_measure.py`).

**Chinese reads one size larger than Latin at the same point size**: the Han counter is fuller, so at equal px it looks heavier. On a mixed cover, take the Chinese at the bottom of the display rung and the Latin at the top.

**Reference values (vslib constants, all measured on ink in the picture)**
- `SUB_SIZE_ZH = 64`, `SUB_SIZE_EN = 62`; `SubStyle.line()` uses 64/62 on all five lines, and only demo/explainer (a shorter body counter) takes 62/62
- measured ink height: Chinese 5.88%, Latin 6.06% of **frame height** (the old 52/54 inked only 4.6–5.1%, under the 5.5% legibility floor -- see `aesthetics/subtitle.md` §1.7)
- line height = size × 1.26 (identical on every line; a line box containing a fraction gets its plate widened outside `cue_windows`)
- line width ceiling `SUB_MAX_W = 1306` = 68% of frame width (the BBC online specification), and the hard per-line character ceiling of 16 (CJK) / 37 (Latin) is enforced by `wrap_text` itself, not only by the gate

## 3. Tracking and leading

| Scene | Tracking | Note |
|---|---|---|
| large Chinese title (≥84px) | **-0.02em** (tighten) | big type only has force when tightened; loose reads cheap |
| Chinese body | 0 | Han carries its own box; it needs no extra tracking |
| Latin all-caps title | +0.04em | capitals must be opened up or they glue together |
| Latin body | 0 | the font ships its own hinting |
| digits / formulas | 0 | TeX decides |

- **Leading**: Chinese 1.5–1.7 × size (multi-line paragraphs); a single-line title 1.0–1.1.
- **Space between paragraphs**: = 0.8 × leading; never smaller than the leading.

## 4. Mixed Chinese/Latin

1. **Baseline**: one line, one baseline, set by the first run's ascent; every other run lands on it with `"ls"` (see §1.2). The old recipe "shift Chinese down by (Latin ascent − Chinese ascent) × 0.06" **never took effect**: `FontBook.draw` aligned by the top of the em box, so nothing was shifted. Never patch an offset by hand inside a scene.
2. **Space**: insert U+2006 SIX-PER-EM SPACE (about 0.167em) between Chinese and Latin/digits; more restrained than a normal space.
3. **Punctuation**: Chinese uses full-width marks. Line-start/line-end restrictions (kinsoku) are enforced by vslib `_KINSOKU_HEAD/_TAIL`:
   - forbidden at line start: `，。、；：？！）》」』】…—·%`
   - forbidden at line end: `（《「『【$¥#`
4. **Dash**: Chinese uses `——` (two U+2014); `--` is forbidden.

## 5. Line breaking (vslib.wrap_text)

Priority order (must not be reversed):
1. break at **punctuation** first (。！？；，)
2. then at **spaces** (Latin)
3. Chinese may break between any two characters, subject to kinsoku
4. with two lines, balance them visually (`_balance2`): the two lines' pixel widths within 18%
5. still too wide after breaking → reduce the size (−2px per step, floor 36px) → if still too wide, truncate with an ellipsis

**Forbidden**
- a single line longer than 34 characters (CJK) / 72 characters (Latin)
- three-line captions (shorten the text instead)
- a break between a number and its unit (`100 °C` may not split)

## 5.5 Optical centring: align the ink, not the em box

Ink is always smaller than the em box, and asymmetrically so. Compute a rect from font metrics (`height = size * 1.75`) and centre it in the container, and the type sits **high**: measured on this machine at ≈ **0.35 × size**, in Chinese and Latin alike (`work/audit/ink_audit.py`: 9/9 call sites that "put text into a box" were off by 12.5–44.5 design pixels). No viewer says "off by 0.35em"; they say "the text isn't in the box".

- **Build containers from ink**: `hug(spr, pad_x, pad_y)` gives a box equidistant from all four ink edges -- equal margin on all four sides is the only real equality.
- **Place labels by ink**: `blit(img, spr, (cx, cy), "mm")` / `ink_anchor(...)` put the **ink's** centre on that point; the vertical anchors `t/m/b` of `book.draw` anchor on ink too.
- Never derive a container size by hand from `book.length()` + `size × 1.75`, and never centre an em-box sprite.
- What enforces this is **gate F3** in `vs qc`: ink centre vs box centre more than 1.5 design pixels apart is red.

**A row of chips/pills shares one width**: `hug(chip, pad_x, pad_y, min_w=row_w)` with `row_w = max(hug(c, pad_x, pad_y)[2] for c in chips)`. A row of unequal widths reads as separate controls rather than one list; measure the width, do not estimate it from the character count.

## 6. Outlines and shadows

| Element | Treatment |
|---|---|
| dark type on a light plate | no outline, only `soft_shadow(radius=26, alpha=90)` |
| light type on a dark plate | no outline; ink colour `#eef3f8` rather than pure white (pure white glares and glows on dark) |
| complex background | add a plate `panel(alpha=170, radius=22)`; an outline is **forbidden** (it dirties the type) |
| formulas | no outline and no shadow at all; the formula must be legible on its own |

**Prohibitions**: captions may not use coloured outlines, glow filters or multiple strokes. That is the most typical source of cheapness.

## 7. What each weight means

```
Regular  = statement
Medium   = body text that must be read
SemiBold = heading levels
Bold     = key conclusions, the core formula
ExtraBold/Black = cover and slogans only, ≤ 5 times per film
```

**Do not bold something just to emphasise it.** At most 2 bolded fragments per screen, and each must carry a real semantic centre.

## 8. Font inventory and licences (fonts/)

| File | Family | Licence | Role |
|---|---|---|---|
| `SmileySans-Oblique.ttf` | 得意黑 Smiley Sans | eaning / free commercial use (attribution retained) | display |
| `MaShanZheng-Regular.ttf` | 马善政毛笔楷书 Ma Shan Zheng | SIL OFL | brush |
| `LXGWWenKai-Regular.ttf` | 霞鹜文楷 LXGW WenKai | SIL OFL + notice retained | prose |
| `PlayfairDisplay-VF.ttf` | Playfair Display | SIL OFL | display / title-serif Latin |
| `SourceSerif4-VF.ttf` | Source Serif 4 | SIL OFL | prose / serif Latin |
| `Fraunces-VF.ttf` | Fraunces | SIL OFL | brush Latin |
| `NotoSansSC-VF.ttf` / `NotoSerifSC-VF.ttf` | 思源黑体 / 思源宋体 Source Han | SIL OFL (reuse the system copy when present) | body / title-serif |
| `Inter-*.ttf`, `JetBrainsMono-*.ttf` | Inter / JetBrains Mono | SIL OFL | body and mono only |

Licence texts live beside the fonts (`OFL-*.txt`, `SIL-LXGWWenKai.txt`, `INTER-LICENSE.txt`). Adding a font requires all five: ① put the file in ② put its licence in ③ register it in `ROLE_FACES` ④ run `typesheet.py` and look at it ⑤ add it to this table.

## 9. Self-check list

- [ ] at most 3 font roles in the whole film
- [ ] every glyph is covered by a face (preflight gate F: missing-glyph detection)
- [ ] Chinese and Latin verified separately (never test only one language)
- [ ] no fake bold, no coloured outline
- [ ] `face_report()` shows no `msyh/simsun/simhei` as a workhorse (that is the missing-font signal)
- [ ] captions use `prose` (WenKai / serif), not an interface hei
- [ ] the two lines of a two-line caption differ by ≤ 18% in width
- [ ] every "text inside a box" builds its box from ink (`hug`) and lands by ink (`blit`/`ink_anchor`); gate F3 green
- [ ] a row of chips/pills shares one width (`min_w`)
- [ ] no kinsoku character at the start or end of a line
- [ ] no number separated from its unit
- [ ] large titles tightened their tracking
- [ ] text on a dark plate is not pure white (`#eef3f8` or softer)
