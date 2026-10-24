# Genre grammar -- what each kind of film owes its audience

> Read this before writing `narration.srt`. It is ~120 lines and it decides the
> pacing, the text budget and the structure. The line's own workflow doc decides
> the procedure; this file decides the *form*.
>
> The numbers here are measured or cited, not tasted. Where a number is a
> convention rather than a measurement, it says so.

## The one dial that governs every genre

Three quantities move together: **speech density** (seconds with voice /
seconds of film), **text on screen** (what the eye reads while the voice talks),
and **motion floor** (what the picture does when nobody is talking). You cannot
lower all three to make a film "calm" -- that produces a dead film. Calm comes
from lowering *speech* and raising *hold*, while motion stays at or above the
floor.

Speech density is printed by `work/build.py` for every scene. Target band per
genre below; >0.72 anywhere is a rejected draft, regardless of genre.

## math-animation

- **Goal**: the viewer can re-derive the result tomorrow, not merely recognise it.
- **Length**: one episode 8-20 min; a course is chapters of that size, never a
  50-min wall. MOOC data (Guo, Kim & Rubin 2014): engagement is roughly flat at
  ~6 min median viewing and falls with length; short segments and Khan-style
  hand construction (1.5-2x) outperform talking slides. So: 6-10 min arcs, each
  with its own cold open, its own worked example, and a recap card.
- **Speech density**: 0.40-0.50. The derivation is drawn; the voice says why each
  step is legal. Silence after each definition, theorem and conclusion.
- **Text**: the formula under discussion plus at most one annotation. Old results
  either fade or move into a corner -- never six live equations.
- **Motion floor**: the construction is live (curves sweep, points travel, the
  cobweb is drawn leg by leg), camera pushes toward the region that changes,
  staggered entrances. Never a static frame while a formula is being explained.
- **Structure**: question -> object -> definition -> example -> theorem ->
  consequence -> what breaks without the hypothesis -> recap.
- **Failure modes**: reading formulas aloud; a slide of formulas with voice-over;
  jumping to the theorem before the object exists; a scene with no hold.

## academic (paper explainer)

- **Goal**: a reader who will never open the paper understands the claim, the
  method and the evidence, in that order.
- **Length**: 10-25 min; chapter per section of the paper.
- **Speech density**: 0.45-0.55. The paper's own structure supplies the holds.
- **Text**: one claim per frame; one figure per scene; cite the section number
  once, not on every frame. Quotes from the paper are quoted, not paraphrased
  into the voice only.
- **Motion floor**: figures build in the order the argument needs (axes, then
  data, then the fitted line, then the residual), zoom to the exact region or
  panel being discussed, crossfade between two panels being compared.
- **Structure**: problem -> why existing answers fail -> the claim -> the method
  in one picture -> evidence -> limitations -> what it changes.
- **Failure modes**: narrating the abstract; a wall of bullet points; showing the
  whole figure at once and pointing with the voice only.

## software-demo

- **Goal**: the viewer can perform the task immediately after watching.
- **Length**: 3-10 min per task; a task longer than that is two tasks.
- **Speech density**: 0.50-0.60. Demos tolerate more speech because the eye is
  already busy following the pointer.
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
- **Speech density**: 0.35-0.45 -- the lowest of all lines, because the page is
  doing work the voice must not duplicate.
- **Text**: <=8 words at a time, on the page, read aloud verbatim or not at all.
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
- **Speech density**: 0.40-0.50.
- **Text**: one concept per scene, named once, then referred to by the picture.
- **Motion floor**: the diagram is drawn in stages, each stage gated by its cue;
  the "wrong" picture and the "right" picture coexist only long enough to compare.
- **Structure**: the intuition everyone has -> where it breaks -> the better
  picture -> one concrete case -> what it predicts -> recap.
- **Failure modes**: starting from the correct model (nothing to replace); too
  many analogies (each one costs a scene); no concrete case.

## product

- **Goal**: the viewer understands what the thing does *by seeing it do it*, and
  remembers one sentence about why it matters.
- **Length**: 15-60 s for a spot; 60-120 s for a launch film. Convention, not
  measurement -- but every second past 30 must add a new demonstration.
- **Speech density**: 0.60-0.70 -- the highest, because the visual is busy with
  the product and the voice is the only text channel.
- **Text**: <=6 words on screen for the whole film, typically the product name and
  one claim. Text is a caption for the footage, never the argument. A frame with
  a paragraph on it is a slide, and a slide is not a product film.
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
  derivation. Keep the explainer's density for the open, not the derivation's.
- academic + math-animation: a paper whose method is a derivation. The paper
  scenes keep the academic structure; the derivation scenes obey math-animation.
- software-demo + product: the launch film is a product film; the tutorial is a
  demo. Do not let a tutorial drift into advertisement pacing.

Illegal mix: a product film with an academic speech density, or a math film whose
formulas are spoken instead of drawn. When in doubt, the stricter text budget
wins -- less text is safe in every genre; more text is safe in none.
