# Production line F · Product film

> Core: **the product, doing the thing, on screen**. Take this line when the
> request is to sell, launch or introduce a product, service or feature.
> A product film is not a tutorial (that is C) and not a concept explainer (E):
> the argument is the footage, the voice is the caption, and text is a last
> resort. Read `references/genre-grammar.md` § product first.

---

## 0. When to take this line

- Launch film, product intro, promo, ad, feature reveal, brand spot, app store
  preview
- The user says: 宣传片 / 产品视频 / 广告 / 发布会 / 卖点 / promo / launch film
- NOT this line: "how do I use this software" (C demo), "why does this work"
  (E explainer), "here is our research" (B academic)

---

## 1. Dependencies

```bash
vs doctor --workflow product
```

No TeX needed. No capture harness needed unless the product is software -- then
borrow `vs screen` from line C for the footage, but keep this line's grammar.

---

## 2. The one-sentence claim

Write at the top of `brief.md`:

```
Claim: <what the viewer can now do / stop worrying about, in <=12 words>
Shot list: <the 3 demonstrations that prove it>
```

If the claim needs two sentences, the product has two films, or the film has no
claim yet. "Powerful, elegant, fast" is not a claim -- it is three adjectives and
no demonstration.

---

## 3. Length and shape

| cut | length |
|---|---|
| spot | 15-30 s |
| launch film | 45-90 s |
| long-form product page | 90-120 s |

Every second past 30 must add a **new demonstration**, not a new adjective.

```
0-2 s     the product already doing the thing (never a logo, never a title card)
2-8 s     the problem it removes, one concrete instance
8-75%     demonstrations, one per scene, each with one visible outcome
last 8 s  the name, once, plus the claim -- no feature list, no logo sting over 1.5 s
```

The product appears inside the first two seconds. This is a convention, not a
measurement, but it is the one every platform's autoplay punishes you for
breaking.

---

## 4. Text budget

- **Typically the product name and one claim**, nothing else, for the whole film.
  A frame that needs a paragraph is a slide, and a slide is not a product film.
- One label per demonstration, if any ("one tap", "40 ms"), and it must be the
  thing the voice is saying at that instant.
- No bullet lists, no feature grids, no spec tables, no paragraph.
- Never write words the picture already shows ("as you can see, the interface is
  clean" -- delete the sentence, keep the shot).

Subtitle conventions still apply (`aesthetics/subtitle.md`; the caption budget
numbers are owned there and by SKILL.md §3): the burned caption is the voice's
text. If the voice can be shorter, cut the voice; do not cut the demonstration.

---

## 5. Motion floor

- Real footage or real screen use. A mock-up drawn in the engine is a fallback
  only when no real capture exists, and it must be labelled as such in `brief.md`.
- Cuts on action; camera moves that follow the hand or the cursor; one slowed
  beat (0.3-0.5x) on the detail that sells the claim.
- Ken-Burns only on still product photography, and only enough to imply a camera
  (<=1.06 scale over 4 s). A drift that reads as a screensaver is worse than a cut.
- No strobing, no blink (`vs flash` still applies). Product films are the genre
  most likely to earn a flash violation with quick cuts between bright frames --
  measure, do not eyeball.

---

## 6. Voice

A product film carries more speech than the other lines for one reason: the eye is
already following the pointer, so the voice is not the only channel. How much is
judgment, not a band -- `references/genre-grammar.md` owns the narration standard.
That does **not** license a wall of speech: leave air after a cue, and the last
demonstration gets a beat of silence to land.

- The voice says what the viewer gets, never what the picture looks like.
- Numbers only when they are the claim ("40 ms", "half the steps"), and the same
  number appears on screen for that beat.
- One mouth for the whole film (`vs voicesim`), and the mouth matches the market:
  Chinese copy -> `xiaohe_max`, English copy -> `xiaohe_en` unless the user names
  another of the four voices.

---

## 7. Gates before delivery

Standard chain (`run_pipeline.sh`), plus:

1. `vs subgate --video` -- the caption is small and rare, so a bad contrast is
   invisible at a glance and fatal on a phone.
2. `vs flash` -- quick cuts between bright product shots.
3. Watch it **with the sound off**: if the film does not communicate its claim
   silently, the voice is carrying weight the picture should carry.
4. Watch it **with the sound on and the screen off**: if the claim is not clear,
   the picture is decorative and the script needs rewriting.

---

## 8. Failure modes (all measured on rejected drafts)

| symptom | cause | fix |
|---|---|---|
| reads like a slide deck | text on screen carrying the argument | delete the text, add a demonstration |
| feels slow at 30 s | two demonstrations stretched, or a logo intro | cut the intro, cut to the second demo |
| feels rushed | five demos in 15 s | drop to two, give each a hold |
| forgettable | no claim, only features | write the one sentence, rebuild the shot list from it |
| cheap | stock footage unrelated to the product | real capture of the real thing, even if uglier |
