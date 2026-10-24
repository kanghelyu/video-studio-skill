# Motion specification

> Goal: **motion with intent**. Every move, scale and fade must carry meaning.
> Meaningless animation is the single biggest source of the cheap look.

---

## 1. Easing curves (two naming systems — do not mix them up)

`vslib` has a set of **intent names** (called directly in scenes); `motion.py` has a set of **curve
names**, the string arguments of `M.ramp(...)` (the `EASINGS` table). Measured distribution of the curve
names passed by scene code across this repo's films: `expo_out` 212 times, `cubic_in_out` 29 times,
`smoothstep` 11 times, `quint_out` 6 times, `back_out` 3 times, `linear` 2 times — the shipped films run
on the second set; a document that writes only the first set is a phantom menu.

| `vslib` intent name | Real curve | Use |
|---|---|---|
| `ease` / `ease_in_out` | smoothstep `3t²−2t³` | default, general-purpose; zero velocity at both ends. **The two are the same function**; `ease_in_out` only spells out the intent |
| `ease_out` | `1−(1−x)³` | **element entrances** (most used): fast out, slow in — it "settles into place" |
| `ease_back` | cubic back | bounce-in (**use sparingly**, ≤ 3 times per film) |
| `clamp01` | — | progress clamping |

| `motion.EASINGS` curve name | Character | Typical use |
|---|---|---|
| `expo_out` | extremely slow tail | fades in, moves settling into place (the most used in this repo) |
| `quint_out` | a tail gentler than expo | pointer/marker gliding into position |
| `cubic_in_out` | zero velocity at both ends, force in the middle | camera push/pull, morphing |
| `circ_out` / `back_out` / `elastic_out` / `spring` | tail that overshoots | only for things that genuinely have mass |
| `expo_in` / `quad_in` | **starts slow, ends fast** | **exits** |
| `linear` | constant speed | progress bars and scan lines, these two only |
| `anticipate` | winds up backwards first | the departure of a key element |

**Laws**
- Entrances always use `ease_out` (or `expo_out`).
- **Exits must not use `ease`**: `ease` is a symmetric smoothstep; "reversing" it is not a reversal —
  fading out with it uses the same velocity curve as fading in. An exit needs a slow start and a fast
  finish, i.e. `expo_in`/`quad_in`.
- **Linear motion is forbidden** (constant speed = mechanical). There is exactly one legal condition:
  **the constant speed is itself the content being expressed** — progress bars, scan lines, and the thing
  under explanation genuinely travelling at constant speed. The two measured legal uses: `samples/euler`
  sweeps θ uniformly from 0 to 2π (uniform rotation *is* the quantity Euler's formula asks you to watch),
  and one Track in `train-tickets` uses linear for a train cruising (coasting at constant speed is the plot, not laziness).
  Beyond that, anything "moving from A to B" must vary its speed at both ends.
- `ease_back`/`back_out`/`spring` are limited to covers and slogans; banned in academic content.
- **Both ends must have zero velocity** (translation class): `ease`/`ease_in_out` (the smoothstep family)
  qualify; `linear` does not; `ease_out` reaches zero only at the **end**, so it belongs to entrances, not to
  moves that "stop somewhere". manim's default `rate_func` is `smooth`, zero-velocity at both ends — this is
  not taste, it is the difference between "the object stopped by itself" and "the edit cut it off".
- **Overshoot is allowed only when the physics says so**: dragged pointers, spring-back controls. Diagrams,
  formulas and axes are always `max(progress) ≤ 1.0`. Remotion's spring **does** overshoot by default
  (mass 1 / damping 10 / stiffness 100 / overshootClamping=false), and copying the default values =
  letting a schematic diagram start jumping rope.

## 2. The duration ladder

```
micro   0.16s        subtitle edge fade (config.json subtitle.fade -- the same number as subtitle.md §1)
        0.18–0.25s   highlight switch
short   0.35–0.5s    element entrance, annotation appearing
medium  0.7–1.0s     formula transformation, camera push/pull
long    1.4–2.0s     chapter transition, big scene change
```

**Tempo law**: in an 8-second scene the total animation time is ≤ 3 seconds; the other 5 seconds are "quiet".
**Quiet costs more than motion** — give the audience time to read.

**Every move must land**: manim's `DEFAULT_WAIT_TIME = 1.0s` is not conservatism, it says
"the move is over = the audience gets to see it stop". One beat = the action + a ≥1.0s still frame;
a picture of pure action with no still frame gives the audience no structure to read.

**Entrances are slower than exits** (NN-g measured: at UI scale, 300ms in / 200–250ms out). The eye
predicts the point of rest; the outbound leg must give it prediction time, the return leg need not.
The ratio is about **1.3 : 1**; a matched in/out pair of elements must never share one duration.

**Animations being too long is far more common than too short** (NN-g verbatim: "It is far more common for
animations to be too long than too short"). When you wonder "should this be slower?", the answer is almost
always no.

## 3. Entrances and exits

When elements enter one after another inside a scene, use **stagger**, and **let the timing follow the
element count**; do not fill in a 0.12 by feel:

```
run_time = 1.0s  (n < 15)  else 2.0s        # manim Write/ShowCreation: total time by member count
lag      = run_time × min(4 / max(1, n), 0.2)   # the neighbour gap this engine takes
```

This law is now code: `M.stagger_plan(n) -> (run_time, lag)`, asserted in
`core/test_motion.py::t_ramp_stagger` (n=4 → 1.0/0.2, n=20 → 2.0/0.4, n=40 → 2.0/0.2).
Substitute the values computed from n; do not copy the examples below:

- 4 elements → lag 0.2s (the ratio is already capped at 0.2; for n≤20 it is always this ratio)
- 12 elements → lag 0.2s, but run_time is still 1.0s, so the group takes 2.2s to finish unrolling — so for
  >8 members raise run_time explicitly or stagger in groups; do not expect the formula to catch it for you
- 20 elements → run_time rises to 2.0s, lag 0.4s
- 40 elements → `4/n` starts to bite, lag returns to 0.2s, keeping the group from dragging out to 8s

What this formula does is make both "3 elements" and "30 elements" read as "one after another"; a fixed
0.12s turns 30 elements into one solid block fading in.

**The law sets the tempo; the window holds the final veto.** A group of elements must finish unrolling
inside its own scene: `lag = min(the rule's lag, (window − single duration) / (n − 1))`.
Measured incident (pvalue-meaning h0): 40 points staggered by `min(4/40,0.2)×2.4 = 0.24s`, the last point
only began to fade in at **5.73 + 0.24×39 = 15.1s**, while the shipping duration of that cell was 12.8s —
**the last ten points never appeared**. preflight's gate D now blocks this (it reports the latest window,
not the earliest: the earliest only tells you 0.1s got clipped, the latest tells you ten points went missing).
In `M.stagger(i, first, delta, cap=1.2)`, `delta=0.08` is only **the default when nobody counted the members**,
not the law; `cap` is what stops the 50th member from popping out only after 4s.

**Forbidden**: all elements appearing at once (it reads as a jump).

## 4. Camera (vslib.Cam)

- Push/pull range: **scale ∈ [0.85, 1.35]**. Larger is vertigo; smaller reads as nothing.
- Pan speed: **≤ 240 px/s**.
- Ken-Burns (slow push/pull on stills) speed: **scale change rate ≤ 0.04/s**.
- A camera move must **have a landing point** — end parked at the focus position the composition spec demands.

## 5. Transitions

| Type | Use | Duration |
|---|---|---|
| Hard cut | **the default**, 80% of scenes | 0 |
| Cross dissolve | replacing elements inside one scene | 0.3s |
| Dip to black | chapter switches | 0.4s (black 0.25 + up 0.15) |
| Push-in | spatial relationships (whole → part) | 0.8s |

**Forbidden**: flips, cubes, light effects, particles, glitch art, zoom blur. These expose amateurism instantly.

## 6. Sync with narration

- Narration reaches a keyword → that element appears **at the same moment or 0.15s earlier** (never later).
- One subtitle cue = one semantic unit; animation start/stop aligns with the cue's start/stop within ±0.1s.
- Scene-cut points = the narration's breath points (end of sentence); **never cut mid-sentence**.

## 7. Formula animation

- Variable substitution: old value fades out via `ease` over 0.25s → new value fades in via `ease_out` over
  0.3s, with no gap between.
- Formula transformation (e.g. expanding a sum): use **term-by-term reveal**, each term staggered 0.1s.
- Formula movement: must use `ease_in_out`, and the travel distance ≤ 400px (beyond that, cut).
- **Forbidden**: rotating formulas, 3D flips.

## 8. Screen-recording motion

- Mouse movement: simulate a real trajectory, `ease_in_out`, duration = distance/1200 + 0.2s.
- Click feedback: an expanding circle, 0.25s, radius 12→28, alpha 180→0.
- Scrolling: constant speed but eased at both ends, 0.6s per screen.
- Between recording and narration use **jump cuts** to compress waiting (drop any loading gap >1.5s).

## 9. Grain, vignette and light (`motion.py`)

| Technique | Parameters | Contract |
|---|---|---|
| `grain(img, t, amount, frames, clump)` | default amount 0.012, frames 8, clump 2; **measured shipping values 0.008–0.010** | **weighted by luma**: `0.22 + 0.78·(1−luma)^1.5` (`core/motion.py:467`) |
| `vignette(img, strength, warm)` | measured at shipping: dark scenes 0.24–0.28, bright scenes 0.16 | presses only the corners, never eats the central information |
| `glow(img, mask, color, radius, intensity)` | intensity ≤ 1.0 | additive bloom, not a neon outline |

Two measured facts about grain (write them down, or someone will dial it back):

- **Cost**: noise is the only thing the encoder is truly paying for. The same paper-plate footage, 3 s of 90
  frames, crf 18: no grain 1.06 Mbps → 0.006 gives 1.78 → 0.010 gives 1.92 → 0.016 gives
  **18.84 Mbps**. With uniform weighting 0.016 already costs 18.8 Mbps; with luma weighting the same
  strength costs only **2.93 Mbps** (6.4×), because the bright areas are barely noised anymore.
- **Look**: film grain lives in the shadows by nature. Grain scattered over a bright picture does not look
  cinematic, it looks **dirty**. So `amount` is not an aesthetic knob, it is a budget knob; the shipping
  values in this repo are **0.008–0.010** (grepping each film's `finish()` default argument: 0.010×5,
  0.008×1), a range that passed visual inspection — do not push it up. Vignette likewise: 0.24×2, 0.26×2,
  0.28×1 (dark scenes) and 0.16×1 (bright scenes).

Grain must take **pre-generated tiles indexed by time** (`frames`, 8 by default), the index is
`int(t * 24.0) % frames` — grain swaps tile **24 times per second**, that is the film cadence, and it also
means in a 60 fps film the same tile repeats for 2–3 frames. **That is correct**; do not "helpfully" switch
to a per-frame index (that makes the noise brand-new every frame and the encoder pays for new content frame
after frame). Recomputing per frame is both slow and expensive.

With `clump>1`, generate at 1/clump resolution first, then upscale with BILINEAR — per-pixel white noise at
1080p reads as "digital noise", not film. Note that `clump` is multiplied by `SCALE` once
(`clump = max(1, round(clump * SCALE))`): **clump is the grain size in design pixels**; a 4K canvas must
scale it by the same factor, or the grain graded on a small proof of one film will come out one size finer
on the master.

## 10. Frame rate and sampling

```
FPS = 30 (engine default); each film declares its own in spec.json's "fps", floor MIN_FPS = 30
```

- The frame rate is **a per-film declaration**, not a global constant: `bin/vs.py::apply_project_spec`
  translates `spec.json`'s `frame`/`fps` into `VS_FPS`/`VS_RENDER_SCALE`, and render, preflight,
  framesheet and videogate all get the same clock. **The gates must run on the number that shipped** —
  wagon-wheel declares 60 fps, and `vs preflight --module` once fell back to the engine default 30,
  printing `! spec.json declares fps 60, the engine uses 30`: that was checking a different film.
- Every animation duration must divide evenly into **this film's** frame rate: at 30 fps 0.2s=6 frames,
  0.5s=15 frames; at 60 fps 0.2s=12 frames, 0.35s=21 frames.
- "Non-integer-frame" durations like 0.13s or 0.37s are forbidden (they cause judder).
- Only films about sampling itself need 60 fps (wagon-wheel uses 60 fps to perform "the same wheel turning
  truthfully at 60 fps"); doubling the frame rate = doubling the frame count = doubling render time and
  bitrate — it is not free.

## 11. Frequency red line for persistent oscillation

Apple HIG Motion explicitly warns: **avoid persistent back-and-forth at ~0.2 Hz**, people are especially
sensitive to that frequency. This engine's `motion.breathe()` default `period=8.5s` (**0.118 Hz**) was
retuned to follow that law: it **used to be** `5.2s = 0.192 Hz`, landing exactly on that line (the docstring
at `core/motion.py:130` records the fact). When "keeping the background alive", hold ≥8s and do not dial the
default back; if you need faster, make it a one-shot ease instead of an oscillation. **3b1b's own
`AnimatedBoundary(cycle_rate=0.25)` is 0.25 Hz** — that is his film and his framing, not a safe value to copy.

## 12. Self-check list

- [ ] no linear translation; translation curves have zero velocity at both ends
- [ ] entrances use ease_out, and the entrance duration > the exit duration (≈1.3:1)
- [ ] still time ≥ 1.5× the animation time, and every move settles for ≥1.0s afterwards
- [ ] multi-element entrances have stagger, with run_time/lag computed from the element count, not 0.12 by hand
- [ ] no overshoot, unless the thing moving genuinely has mass
- [ ] no persistent 0.15–0.3 Hz back-and-forth
- [ ] camera scale ∈ [0.85, 1.35]
- [ ] no forbidden transitions
- [ ] animation aligned to narration/subtitle within ±0.1s
- [ ] every duration divides evenly into the frame rate
