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
| F + E | Product film with a "why it works" scene → primary F; the explainer scene keeps E's narration grammar, not F's |

**Mixing rules**

The mixing grammar itself is owned by `references/genre-grammar.md` § "Mixing
lines inside one film" (legal mixes, explicit visual transitions, palette
consistency, and the stricter-text-budget-wins tiebreak). The routing decision
is only what the table above says: primary line by majority of runtime, the
rest as inserts.

## 4. Language decision

- User writes in Chinese → the whole film in Chinese (subtitles, narration, figure captions).
- User writes in English → the whole film in English.
- User wants bilingual → Chinese primary + English/Japanese/etc secondary (see `aesthetics/subtitle.md` §6).
- **Terminology**: a technical term may carry its original language in parentheses at first occurrence; single language afterwards.
- **On-screen text follows the audience's language, not the user's chat language.** If the user asks in Chinese for an English-market product film, the frame is English.

## 5. Duration decision

If unspecified, use these defaults:

| Type | Default duration |
|---|---|
| Short explainer | 60–90s |
| Standard explainer | 5–12 min |
| Deep academic | 10–25 min |
| Software demo | 3–10 min |
| Story | 3–8 min |
| Math episode | 8–20 min |
| Product spot | 15–60 s |

Scene count is not a default: it follows from the script, never the other way
around.

Genre lengths (and the MOOC evidence behind chaptering teaching lines into
6–10 min arcs), **and the narration standard itself** -- spine, conclusion, the
four bans, and where silence goes -- are owned by `references/genre-grammar.md`.

**Speech-rate conversion**: write the narration script first → derive the duration
backwards with `vs plan --from-script`; the measured speech-rate bands live in
`references/voice.md`. **Never fix a duration first and stuff content into it.**
Then place `[[hold]]` where the viewer has something to look at; the density
column `work/build.py` prints is a diagnostic to read afterwards, not a target.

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
   touches**. Do not load all fourteen documents; the reading budget is owned
   by the skill map (SKILL.md §0).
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
