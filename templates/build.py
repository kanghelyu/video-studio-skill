# -*- coding: utf-8 -*-
"""build -- turn the scene scripts into narration.srt, narration_en.srt and spec.json.

The film is authored against fixed slots: every cue owns a slice of its scene,
and both languages must fit their slice.  That is what lets one 4K picture
serve the Chinese and the English edition.

    python work/build.py            # write, then print the budget
    python work/build.py --check    # only measure
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent

LAG = 0.30
GAP = 0.60
TAIL = 0.90
MIN_SLOT = 3.2
MAX_SLOT = 7.0
RATE_ZH = 5.15          # measured on this voice: 5.1-5.8 Han chars per second
RATE_EN = 13.8          # Latin characters per second
SAFETY = 1.12


def han(s: str) -> int:
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


def latin(s: str) -> int:
    return sum(1 for c in s if c.isascii() and c.isalnum())


def load(folder: Path):
    scenes = []
    for p in sorted(folder.glob("s*.txt")):
        head = p.read_text(encoding="utf-8").splitlines()
        m = re.match(r"#\s*(\w+)\s+([\d.]+)", head[0])
        if not m:
            raise SystemExit(f"x {p}: first line must be '# id seconds'")
        cues = [ln.strip() for ln in head[1:] if ln.strip() and not ln.startswith("//")]
        scenes.append((m.group(1), float(m.group(2)), cues, p.name))
    return scenes


def slot_for(text: str, lang: str) -> float:
    if lang == "zh":
        est = han(text) / RATE_ZH + 0.45
    else:
        est = latin(text) / RATE_EN + 0.45
    v = est * SAFETY + 0.55
    v = max(MIN_SLOT, min(MAX_SLOT, v))
    return round(v * 30) / 30.0


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    zh = load(HERE / "script_zh")
    en = load(HERE / "script_en")
    if [s[0] for s in zh] != [s[0] for s in en]:
        raise SystemExit("x scene ids differ between the two scripts")
    for (sid, _, a, _), (_, _, b, _) in zip(zh, en):
        if len(a) != len(b):
            raise SystemExit(f"x {sid}: {len(a)} zh cues vs {len(b)} en cues")

    srt_zh, srt_en = [], []
    order, scenes, events, obs = [], {}, {}, {}
    beats = {}
    t_abs = 0.0
    first = 1
    rows = []
    for (sid, _declared, zc, zname), (_, _, ec, _) in zip(zh, en):
        order.append(sid)
        scenes[sid] = []
        beats[sid] = []
        t_local = 0.4
        scene_slots = 0.0
        speech_slots = 0.0
        n_cues = 0
        for i, (zt, et) in enumerate(zip(zc, ec)):
            hm = re.match(r"\[\[hold\s+([\d.]+)\]\]", zt)
            if hm:
                if not re.match(r"\[\[hold\s+([\d.]+)\]\]", et):
                    raise SystemExit(f"x {sid}: hold markers differ between scripts")
                hl = round(float(hm.group(1)) * 30) / 30
                t_local += hl
                scene_slots += hl
                continue
            idx = first + n_cues
            n_cues += 1
            scenes[sid].append(idx)
            sl = slot_for(zt, "zh")
            events[str(idx)] = round((t_local - LAG) * 30) / 30
            beats[sid].append(round(t_local * 30) / 30)
            srt_zh.append((idx, t_local, t_local + sl, zt))
            srt_en.append((idx, t_local, t_local + sl, et))
            t_local += sl
            scene_slots += sl
            speech_slots += sl
            if han(zt) > 30:
                print(f"! {sid}/{idx}: {han(zt)} Han chars")
        dur = round((scene_slots + TAIL) * 30) / 30
        obs[sid] = dur
        t_abs += dur
        first += n_cues
        rows.append((sid, n_cues, dur, zname, speech_slots / max(dur, 1e-9)))

    total = sum(obs.values())
    print(f"{'scene':8} {'cues':>5} {'sec':>7} {'speech':>7}")
    for sid, n, dur, _, dens in rows:
        # `speech` is a diagnostic column, not a verdict: there is no density
        # target to hit (the narration standard is in references/genre-grammar.md).
        print(f"{sid:8} {n:>5} {dur:>7.1f} {dens:>6.0%}")
    print(f"{'TOTAL':8} {first - 1:>5} {total:>7.1f}  = {total / 60:.1f} min")
    print(f"mean cue {total / max(1, first - 1):.2f}s")

    if args.check:
        return

    def write_srt(rows, path):
        out = []
        for idx, a, b, text in rows:
            out.append(f"{idx}\n{ts(a)} --> {ts(b)}\n{text}\n")
        Path(path).write_text("\n".join(out), encoding="utf-8")

    write_srt(srt_zh, PROJ / "narration.srt")
    write_srt(srt_en, PROJ / "narration_en.srt")
    (HERE / "beats.json").write_text(json.dumps(beats, indent=1), encoding="utf-8")

    spec = json.loads((PROJ / "spec.json").read_text(encoding="utf-8"))
    spec["scene_order"] = order
    spec["scenes"] = scenes
    spec["events"] = events
    spec["observation_ends"] = obs
    spec["params"] = {"LAG": LAG, "GAP": GAP, "HOLD": 0.50, "SUB_PAD": 0.25}
    (PROJ / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    print("wrote narration.srt, narration_en.srt, spec.json")


if __name__ == "__main__":
    main()
