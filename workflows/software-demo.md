# Production line C · Software demo (Computer Use)

> Core: **really operating real software**. Not a slideshow of screenshots — the viewer must see the software actually being used.
> Pipeline (verified): `gdigrab` screen capture + keyboard/mouse injection + ffmpeg stitching + focus highlighting.

---

## 0. When to take this line

- Introducing / tutorializing / reviewing some software, website, IDE, terminal tool, App
- Decision key: **real interaction must be shown** (click, type, scroll, response)

If it only explains concepts and needs no operation → take **E Knowledge explainer**.

---

## 1. Dependencies and verification

```bash
vs doctor --workflow demo
```

Required (verified on this machine):
- ffmpeg with `gdigrab` ✅ (screen capture)
- Python `pywin32` / `pyautogui` (keyboard/mouse injection)
- TTS ✅

**Permissions**: screen recording needs a capturable desktop in the foreground. A remote session / locked screen will fail — confirm it first.

---

## 2. Production process

### 2.0 Safety first (the red lines unique to this line)

**Operate only windows you opened yourself.** Keyboard/mouse injection lands on the foreground window,
and the foreground window may be something the user is writing right now. A pit we have fallen into:
`notepad.exe` **restores the user's last session** (contents included), so "the Notepad I opened myself"
turned out to hold someone else's clipboard. Rules:

1. Prefer targets with **no user state** (Calculator, Paint, one page of System Settings).
2. When a text target is needed, **create a file with a name of your own** and open that; the title is then the unique identifier.
3. Before recording, use the `window` subcommand to **print** the title and rect you are about to operate on, and confirm it is your window.
4. Never `--rect` full-screen record (it captures notifications, the password manager, other documents).
5. When done, kill only processes you started; if unsure, leave them running and report to the user.

### 2.1 Write the actions as a plan, not improvisation

```json
// samples/calc-demo/plan.json
{
  "target": "计算器|Calculator",
  "place": [120, 70, 1500, 860],
  "tail": 5.0,
  "steps": [
    { "t": 0.0, "action": "focus" },
    { "t": 1.4, "action": "type", "text": "12*8=", "delay": 135 },
    { "t": 5.2, "action": "key", "keys": "ESC" },
    { "t": 6.4, "action": "type", "text": "7*7=", "delay": 135 }
  ]
}
```

There are only six actions: `focus` / `type` / `key` / `click` / `move` / `wait`.
Every step must carry a time point, and once the take is recorded you must be able to see its result in the frames — if you cannot see it, it did not happen.

`place` beats `maximize`: a maximized window sits at (-9,-9) and reaches past the screen, and
gdigrab outright refuses the crop; fixed geometry also keeps the click coordinates and the zoom
regions valid after the film moves to another machine.
`play` **verifies** the placement result: a wrong size errors out and stops rather than silently recording a wasted take.

### 2.2 Locating and recording

```bash
python core/screenrec.py window --title "计算器|Calculator"   # see clearly who you are about to operate on
python core/screenrec.py play --plan samples/<x>/plan.json \
       --out samples/<x>/work/take01.mp4
```

`play` completes the chain itself: locate → place → start recording → inject per the plan → wrap up.
**DPI is this line's most common wreck**: `screenrec` declares `PROCESS_PER_MONITOR_DPI_AWARE` at import
time, because gdigrab and `SetCursorPos` work in physical pixels while an undeclared process gets window
rects as scaled virtual values — on a 125% screen the entire crop box lands in the wrong place.

### 2.3 Normalisation and camera

```bash
python core/screenrec.py assemble --clips work/take01.mp4,work/take02.mp4 \
       --out work/take_1080.mp4 --freeze-last 1.6     # freeze the last frame, to catch narration that runs over
python core/screenrec.py zoomify --in work/take_1080.mp4 \
       --json samples/<x>/zooms.json --out work/demo_silent.mp4
```

In `zooms.json` each segment is `{"t0","t1","from":[cx,cy,z],"to":[...],"ease"}`, coordinates normalized.
**The push-in must land on the element actually being read**: the calculator's right-aligned digits sit at
cx≈0.66, so pushing them to frame center only pushes in on an empty display box (the second wreck this line has hit).
The ease names are shared with `motion.py` (`cubic_in_out`, `expo_out`, `spring`…).

### 2.4 Voiceover, subtitles and compositing

A screen recording has no baked-in subtitles, so **mix bakes them** (do not add `--no-subs`):

```bash
vs tts  --srt narration.srt --outdir work/tts --style demo --write-cues
vs bounds --meta work/tts/meta.json --out work/bounds.json
vs timeline --spec spec.json --srt narration.srt --meta work/tts/meta.json \
            --bounds work/bounds.json --outdir work
vs mix --timing work/timing.py --meta work/tts/meta.json \
       --video work/demo_silent.mp4 --subs-dir work/subs --line demo --palette slate \
       --out final.mp4
```

The sum of `spec.json`'s `observation_ends` must be ≥ the total narration length; if it falls a little short, patch
it with `--freeze-last`, and **never** let the audio outrun the picture (the viewer would watch a black screen still talking).

- Technical terms (menu names, shortcuts) use the `code` role (monospace font)
- Shortcuts use one uniform format: `Ctrl+Shift+P` (capitalized initials, no spaces around the plus)
- The voiceover states what is about to happen **0.15s before** the action, and the result 0.5s after it completes
- **Never** narrate at length while the action is in progress (it buries the understanding of the operation itself)

---

## 3. Composition (screen-recording specific)

- The demonstrated window is **centered**, margin ≤ 120px
- If a full-screen complex UI must be shown → zoom into the region rather than scaling down
- Focus highlight ring: radius = target size × 0.8, 4px stroke in a semantic colour
- Cursor ripple: 0.25s, r 12→28, alpha 180→0

**Forbidden**
- Desktop icons, the taskbar, the browser bookmark bar on screen (unless they are the content itself)
- A wandering mouse (every movement must have a purpose)
- Errors / stack traces on screen (unless the lesson needs them, and then explain them)

---

## 4. Voiceover and subtitles

- The voiceover states what is about to happen **0.15s before** the action ("接下来我们打开设置" — "next we open Settings")
- The result is stated 0.5s after the action completes ("可以看到响应时间从 800ms 降到 120ms" — "you can see the response time drop from 800ms to 120ms")
- **Never** narrate at length while the action is in progress (it buries the understanding of the operation itself)

The subtitle spec follows `aesthetics/subtitle.md`, except:
- Technical terms (menu names, shortcuts) use the `code` role (monospace font)
- Shortcuts use one uniform format: `Ctrl+Shift+P` (capitalized initials, no spaces around the plus)

---

## 5. Quality red lines

| Item | Threshold |
|---|---|
| Idle gap with no action, single segment | ≤ 1.5s |
| Mouse movement speed | ≤ 1200 px/s |
| Typing speed | 160–200 wpm |
| Window margin | ≤ 120px |
| Focus region share of frame | ≥ 25% |
| Irrelevant UI on camera | **0** |

---

## 6. Common failure modes

| Failure | Fix |
|---|---|
| Desktop icons / notifications on camera | Clean up before recording, or crop them out with `--region` |
| Long loading gap | Jump-cut in post |
| Wandering mouse | Script the movement; every step has a purpose |
| UI too small to read | Zoom into the region instead of scaling the whole frame down |
| Privacy captured on screen | Clean up before recording, mosaic it in post |
| Subtitles cover the UI's bottom bar | **Place the window correctly before talking about subtitles**: `place`'s bottom edge must stop above y=820 (design pixels); the subtitle band y 820..1020 belongs to the desktop. Measured: calc-demo placed the calculator at `[120,70,1500,860]`, so the window's bottom edge 930 sat right on the subtitle band, and the cue `依次敲 12、乘、8、等号` ("press 12, times, 8, equals in turn") smeared the 1/2/3 and = keys — on the demo line the protagonist is the key being operated, and it must not be covered by a subtitle. Change to `[120,70,1500,750]` and re-record one take (16s, a one-minute cost). A backing plate is only a remedy, not a fix |
| Action and voiceover out of sync | Voiceover 0.15s ahead, result 0.5s behind |
