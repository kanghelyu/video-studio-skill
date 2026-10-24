# Workflow routing · Router

> The user says one sentence, and you must decide the production line within **30 seconds**. Wrong line = the whole film is scrap.
> This file is the **only** routing authority.

---

## 1. The six production lines

| # | Line | Trigger | Rendering core | Workflow file |
|---|---|---|---|---|
| A | **Math animation** | Mathematical objects must be visualized (geometry, function graphs, transforms, topology, groups, complex numbers, manifolds) | In-house Manim-style engine (vslib + latex) | `math-animation.md` |
| B | **Academic explainer** | Explaining papers/theorems/concepts/derivations, **every formula must fully compile**, diagrams and sketches allowed | LaTeX→dvipng + composition engine | `academic.md` |
| C | **Software demo** | Requires really operating some software/website/IDE/terminal; the viewer must be able to repeat the task | gdigrab screen capture + keyboard/mouse injection | `software-demo.md` |
| D | **Story picture book** | Narrative, fable, children, literature, scene reenactment | SVG canvas → Edge rasterization → Ken-Burns | `story.md` |
| E | **Knowledge explainer** | General science/business/concept; no formulas, no real operations, no characters needed | Composition engine + chart demonstrations | `explainer.md` |
| F | **Product film** | Selling/launching/introducing a product or feature; the argument is footage of the thing working | Real footage or `vs screen` capture, minimal type | `product.md` |

## 2. Decision tree

```
Q1. Is the goal to sell or launch something, and the product can be shown working?
    YES → F Product film       (a tutorial about the same product is C)
    NO  ↓

Q2. Does it require really operating external software / a webpage / an IDE,
    so that the viewer could repeat the steps?
    YES → C Software demo
    NO  ↓

Q3. Are there math formulas or symbolic derivations that must be typeset exactly?
    YES →
        Q3a. Is the subject "the motion/transformation of a mathematical object itself"?
             YES → A Math animation
             NO  → B Academic explainer
    NO  ↓

Q4. Is there a narrative (characters / plot / timeline / emotional arc)?
    YES → D Story picture book
    NO  → E Knowledge explainer
```

C vs F is the one that gets misrouted: the same screen recording serves both, but
a demo teaches a task and a product film sells an outcome. If the user says "show
people what it does" it is F; if they say "show people how to do it" it is C.

## 3. Mixed lines (common!)

Real requests are often mixed. Pick the primary line by **majority of runtime**; treat the rest as inserts.

| Combination | Handling |
|---|---|
| A + B | Math video with voiceover → primary A, formulas use B's LaTeX pipeline |
| B + C | Explain a paper and demo its code → primary B, code segments recorded via C |
| C + E | Software tutorial → primary C, concept segments via E |
| D + E | Narrative science explainer → primary D, expository segments via E |
| F + C | Product film whose demo is a screen → primary F, footage via C's capture; F's grammar (text budget, length) wins |
| F + E | Product film with a "why it works" scene → primary F; the explainer scene keeps E's density, not F's |

**Mixing rules**
1. Every scene declares which line it belongs to and is judged by that line's
   grammar (`references/genre-grammar.md` § mixing).
2. Switching lines requires an **explicit visual transition** (a chapter card or a
   dissolve -- not a dip to black between two bright shots, which blinks).
3. The **palettes of the different lines must be consistent**.
4. The subtitle spec is uniform throughout, and the stricter text budget wins:
   less text is safe in every genre, more text is safe in none.

## 4. Language decision

- User writes in Chinese → the whole film in Chinese (subtitles, narration, figure captions).
- User writes in English → the whole film in English.
- User wants bilingual → Chinese primary + English/Japanese/etc secondary (see `aesthetics/subtitle.md` §6).
- **Terminology**: a technical term may carry its original language in parentheses at first occurrence; single language afterwards.
- **On-screen text follows the audience's language, not the user's chat language.** If the user asks in Chinese for an English-market product film, the frame is English.

## 5. Duration decision

If unspecified, use these defaults:

| Type | Default duration | Scene count |
|---|---|---|
| Short explainer | 60–90s | 4–6 |
| Standard explainer | 3–5 min | 8–14 |
| Deep academic | 8–12 min | 16–26 |
| Software demo | 2–4 min | 6–12 |
| Story | 2–5 min | 10–18 |
| Math episode | 8–20 min | 12–24 |
| Product spot | 15–60 s | 4–8 |

Teaching lines are chaptered into 6–10 min arcs (MOOC engagement: median viewing
~6 min, Guo, Kim & Rubin 2014): a 40-min lecture with no internal recaps is a
40-min drop-off, whatever the density.

**Speech-rate conversion**: Chinese narration ≈ **4.6 characters/second** (baseline TTS speech_rate=0).
Write the narration script first → derive the duration backwards with `vs plan --from-script`; **never fix a duration first and stuff content into it**. Then add `[[hold]]` slots and check the density `work/build.py` prints.

## 6. Output directory convention

```
~/.workbuddy/video-studio/samples/<slug>/
  brief.md          requirements + routing decision
  script.md         narration script (per scene)
  storyboard.md     shot table (timecode + frame description + subtitles)
  narration.srt     subtitles
  voice/            per-line TTS
  frames/           rendered frames
  video.mp4         silent video
  final.mp4         final film
  qc/               QC reports
```

## 7. Mandatory steps after routing

1. State in `brief.md`: **line, language, duration, palette, target audience, one-sentence claim**.
2. Load by map (`skill/video-studio/SKILL.md` §0): the line's `workflows/*.md`, then
   `references/genre-grammar.md`, then **only the aesthetics specs the scene
   touches**. Do not load all fourteen documents; total budget ~700 lines per film.
3. Run `vs doctor --workflow <line>` to confirm the dependencies this line needs.
4. Run `vs rsi report` and read the lessons targeting this line (**before** writing
   the script, not after the render fails).

## 8. Common misroutes

| Misroute | Correct |
|---|---|
| "讲一下傅里叶变换" ("explain the Fourier transform") routed to C | No software operation → A (math animation) |
| "介绍一下这个 App" ("introduce this App") routed to C | If the goal is to sell it → F product; if the goal is to teach it → C demo |
| "推导一下欧拉公式" ("derive Euler's formula") routed to A | No mathematical object in motion, only symbolic derivation → B |
| "讲一个数学家的故事" ("tell a story about a mathematician") routed to B | Narrative present → D (formula inserts use B's pipeline) |
| A product film routed to E and delivered as a bullet-point explainer | Only real footage of the thing working → F |

## 9. When unsure

**Ask the user, do not guess.** One sentence is enough:
> "这个内容我打算走【学术讲解】产线（公式 LaTeX 精确排版 + 示意动画），还是你更希望做成【数学动画】（函数/几何在画面里动起来）？" ("I plan to run this through the [Academic explainer] line (exact LaTeX formula typesetting + schematic animation) — or would you rather have it as [Math animation] (functions/geometry moving on screen)?")

Offering 2–3 concrete options, each with a 20-second preview description, beats a long explanation by far.
