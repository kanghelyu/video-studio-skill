# Genre grammar -- what each kind of film owes its audience

> Read this before writing `narration.srt`. It is ~120 lines and it decides the
> form; the line's own workflow doc decides the procedure.
>
> Two kinds of statement appear here: **judgment** (what the film is for) and
> **measured fact** (a number the engine enforces or an incident produced). A
> number never settled whether a viewer understood anything, and no number ever
> will. Where a figure is a convention rather than a measurement, it says so.
>
> This file is the single owner of the narration standard. Workflow documents
> point here; they do not restate it.

## The narration standard

**One line of argument, landed.** Each scene carries the spine -- the step the
picture is making -- and each act ends with what follows from it. That is the
whole obligation. **Coverage is not a goal.** A film that drops side proofs,
parameter tables, worked examples and book apparatus it does not lean on is
better than a complete film nobody follows. Say less, be followed.

**The test on every cue, before it is voiced:** could a person looking at this
frame understand this sentence the first time they hear it, without replaying it
and without reading anything? If it makes them hold two clauses at once, names a
thing the frame does not show, or reads like written prose instead of speech, it
is not finished. 讲人话 is the standard; nothing below outranks it.

### The four bans

1. **Never speak a formula that is not on the frame at that beat** (or one beat
   earlier -- a cue's beat is its start, so introduce what you are about to say).
   If it cannot be on screen there, cut the cue or put it on screen: a picture
   change is a legitimate answer, the voice saying it anyway is not. Applies to
   example and theorem numbers that are not the on-screen caption.
2. **No invented analogies for the sake of intuition.** Follow the source's own
   wording, or an established named intuition (cobweb plot, stretch-and-fold).
   If neither exists, state the mathematics plainly.
3. **No backfill at a scene tail.** An explanation of something said twenty cues
   ago belongs at the beat where the eye reaches it, not appended to the end of
   the scene file. Written in book order with the leftovers parked last, every
   scene ends with minutes of dead air after the picture stopped moving.
4. **No cue that labels what the frame already shows.** "The left panel shows the
   parabola and the diagonal" is a caption, not narration. Make the picture
   legible once -- say how to read it and what to watch for -- then be quiet
   while it draws. Reading aloud a formula the eye can read is the same defect:
   ears and eyes fighting over one datum.

Also out: rhetoric and advertising ("the playground of the whole subject", "the
only stage that matters"), a question raised and then abandoned, a term used in
the same breath it appears without definition, and reporting the answer to a
computation instead of doing it. Pace follows difficulty -- definitions slow,
routine consequences fast.

### Latitude

Cue length, how many cues a scene carries, where the breaths go, when to say
almost nothing -- yours, scene by scene, judged only by the test above. A cue may
be a dozen characters; silence may sit in the middle of an act.

### Silence

The default is **continuous narration**: cues follow one another at the engine's
gap floor, and a scene ends about half a second after its last word -- the way
the original engine scheduled films before any of this was written down
(`start = max(event + LAG, previous tail + GAP)`). A viewer who is keeping up
does not need a pause after every sentence, and low-information moments get none
at all: after an attribution, after a card the eye has already read, at a
transition -- the next cue starts straight away.

Silence is the **exception**, granted when the eye genuinely has work: a
construction being drawn leg by leg, a formula worth reading, a result that
needs a moment to sink in. When granted it is short. Never bank silence at the
end of a scene, never pad an opening: after the brand intro and the reference
card the film goes straight into its first cue.

How much, and where exactly: the agent's call, judged by one test -- would a
viewer *use* this pause to read or watch something, or are they just waiting?
Also keep the three quantities moving together: **speech**, **text on screen**,
and the **motion floor**. You cannot lower all three to make a film calm -- that
produces a dead film. Calm comes from lowering speech while motion stays at or
above the floor. `work/build.py` prints a density figure per scene: read it as a
**diagnostic after the fact**. It has no band to satisfy and no target; a scene
must never be re-cut to move the number.

## math-animation

- **Goal**: the viewer can re-derive the result tomorrow, not merely recognise it.
- **Length**: one episode 8-20 min; a course is chapters of that size, never a
  50-min wall. MOOC data (Guo, Kim & Rubin 2014): engagement is roughly flat at
  ~6 min median viewing and falls with length; short segments and Khan-style
  hand construction (1.5-2x) outperform talking slides. So: 6-10 min arcs.
- **Voice**: the derivation is drawn, so the voice says only why each step is
  legal and what it buys. It stops while the construction moves.
- **Text**: the formula under discussion plus at most one annotation. Old results
  either fade or move into a corner -- never six live equations.
- **Motion floor**: the construction is live (curves sweep, points travel, the
  cobweb is drawn leg by leg), camera pushes toward the region that changes,
  staggered entrances. Never a static frame while a formula is being explained.
- **Structure**: a default shape, not a checklist -- question, object, definition,
  example, theorem, consequence, what breaks without the hypothesis. Drop any
  stage the spine does not need.
- **Failure modes**: reading formulas aloud; a slide of formulas with voice-over;
  jumping to the theorem before the object exists; a scene with no silence;
  narrating for completeness.

## academic (paper explainer)

- **Goal**: a reader who will never open the paper follows the claim and why it
  holds. Not: every sentence of the paper.
- **Length**: 10-25 min; chapter per section of the paper.
- **Voice**: the paper's own structure supplies the pauses. One idea per breath.
- **Text**: one claim per frame; one figure per scene; cite the section number
  once, not on every frame. Quotes from the paper are quoted, not paraphrased
  into the voice only.
- **Motion floor**: figures build in the order the argument needs (axes, then
  data, then the fitted line, then the residual), zoom to the exact region or
  panel being discussed, crossfade between two panels being compared.
- **Structure**: a default shape -- problem, why existing answers fail, the claim,
  the method in one picture, evidence, limitations. Off-spine stages go.
- **Failure modes**: narrating the abstract; a wall of bullet points; showing the
  whole figure at once and pointing with the voice only.

## software-demo

- **Goal**: the viewer can perform the task immediately after watching.
- **Length**: 3-10 min per task; a task longer than that is two tasks.
- **Voice**: demos carry more speech than any other line because the eye is
  already following the pointer -- say what is about to happen, confirm what
  happened, and stay out of the way otherwise.
- **Text**: the keystroke or the command, plus one label. No bullet summaries of
  what the viewer just watched happen.
- **Motion floor**: real capture (gdigrab), a deliberate camera push onto the
  region of interest, cursor highlighted, an occasional slowed-down beat for a
  small target. Never a static screenshot narrated over.
- **Structure**: outcome first (show the finished state) -> prerequisites ->
  step by step -> the failure everyone hits -> verification -> next step.
- **Failure modes**: recording at a resolution the viewer cannot read; mouse
  wandering; speaking while typing; no camera move so the viewer hunts for the
  change.

## story / picture-book

- **Goal**: a child (or an adult in a quiet mood) follows one character through
  one change.
- **Length**: 3-8 min.
- **Voice**: the lowest of all lines -- the page is doing work the voice must not
  duplicate.
- **Text**: one short line at a time, short enough that a child can hold it in
  mind while the picture moves; read aloud verbatim or not at all.
- **Motion floor**: Ken-Burns on every page, parallax between layers, a page turn
  or a dissolve on scene change, one element that actually moves (a leaf, a
  lantern, the character's hand).
- **Structure**: ordinary world -> the want -> the obstacle -> the turn -> the
  return changed.
- **Failure modes**: explaining the picture; a new character with no visual
  anchor; motion so uniform it reads as a slideshow with zoom.

## explainer (general science)

- **Goal**: replace one wrong intuition with one right one.
- **Length**: 5-12 min.
- **Voice**: one concept at a time; named once, then referred to by the picture.
- **Motion floor**: the diagram is drawn in stages, each stage gated by its cue;
  the "wrong" picture and the "right" picture coexist only long enough to compare.
- **Structure**: a default shape -- the intuition everyone has, where it breaks,
  the better picture, one concrete case, what it predicts.
- **Failure modes**: starting from the correct model (nothing to replace); too
  many analogies (each one costs a scene); no concrete case.

## product

- **Goal**: the viewer understands what the thing does *by seeing it do it*, and
  remembers one sentence about why it matters.
- **Length**: 15-60 s for a spot; 60-120 s for a launch film. Convention, not
  measurement -- but every second past 30 must add a new demonstration.
- **Voice**: the highest of any line, because the visual is busy with the product
  and the voice is the only text channel. Leave air after a cue.
- **Text**: typically the product name and one claim. Text is a caption for the
  footage, never the argument. A frame with a paragraph on it is a slide, and a
  slide is not a product film.
- **Motion floor**: real product footage or real screen use, camera moves that
  follow the hand, cuts on action, a slowed beat on the one detail that sells it.
- **Structure**: product in action within the first 2 s -> the problem it removes
  -> two or three demonstrations -> the name, once, at the end.
- **Failure modes**: a feature list; a logo intro; voice describing what the
  picture already shows ("as you can see, the interface is clean"); music louder
  than the claim; no demonstration at all.

## Mixing lines inside one film

A film may mix, but each scene declares which line it belongs to and is judged by
that line's grammar. The usual legal mixes:

- math-animation + explainer: the cold open is an explainer scene, the body is a
  derivation.
- academic + math-animation: a paper whose method is a derivation. The paper
  scenes keep the academic structure; the derivation scenes obey math-animation.
- software-demo + product: the launch film is a product film; the tutorial is a
  demo. Do not let a tutorial drift into advertisement pacing.

Illegal mix: a product film narrated like a paper, or a math film whose formulas
are spoken instead of drawn. When in doubt, **less text** -- it is safe in every
genre; more text is safe in none.

## Numbers that are not up for negotiation

They do not live here. Caption budget (16 CJK / 37 Latin characters a line, at
most 2 lines, dwell 0.6-7.0 s, flicker gap 0.4 s): `aesthetics/design.md` §Subtitles, enforced
by `core/subgate.py`. Speech-rate bands and TTS take limits: `references/voice.md`.
Timeline gates: `references/qc-gates.md`. Flash, contrast and safe areas:
`references/standards.md`. Those are engine-enforced or incident-backed; argue
with the picture, not with them.
