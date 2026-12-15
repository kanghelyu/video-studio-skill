# Video Studio — legacy workflow archive

This repository is the public archive of the **legacy Video Studio skill** (v3.x): the workflow instructions that drove the local Video Studio rendering engine before the move to **DeepSeek Flow** (DSF) workflows.

It preserves the full instruction set:

- `SKILL.md` — the old skill map and cross-genre laws.
- `workflows/` — the old router and the six production-line procedures (math animation, academic explainer, software demo, story, explainer, product film).
- `references/` — narration grammar, scene API contract, pipeline, QC gates, voice, standards, RSI log.
- `aesthetics/design.md` — typography, colour, subtitles, composition and motion.
- `rsi-lessons.md` — accumulated engine lessons up to 2026-10-26.
- `templates/build.py` — the slot/hold/density builder used by the old workflow.

## Status

**Legacy / archived.** This is not the active production procedure. New work uses self-contained **DSF workflows** authored in DeepSeek Flow, which carry their own intake, production, render, QC and delivery gates. The local rendering engine (`bin/`, `core/`, fonts, BGM, formula cache and samples) is separate from this archive and is not included here.

The documents are kept for provenance and for anyone who wants to understand how the old workflow worked. They are not needed by the DSF workflows; do not treat them as a runtime dependency.

## License

MIT — see [LICENSE](LICENSE).
