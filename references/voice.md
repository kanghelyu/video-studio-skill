# Voice · one engine, one call path

> Read this when the job touches voiceover, captions spoken aloud, or `vs tts`.
> Budget: ~90 lines. The studio never launches the worker; `core/voxctl.py` calls
> `tts-stack/vox_client.py` on 127.0.0.1:8078 and owns the VRAM floor.

## The rule

Voiceover is produced by this machine's VoxCPM2 worker and by nothing else. The
studio never launches the worker, never imports `voxcpm` or `torch`, never calls a
cloud API: `core/voxctl.py` imports `tts-stack/vox_client.py` and calls
`say(text, voice, out, takes)` and `shutdown()`. The client is the one that checks
free VRAM against its `MIN_FREE_GIB` floor, waits out the ~25 s model load through
`/health`, and retries the 503 "model still loading".

```
$VS/bin/vs voices --status                       # worker state, the four voices, free VRAM
$VS/bin/vs tts --project P --voice xiaohe_max    # name the mouth
VOICE=xiaohe_en ./run_pipeline.sh                # or do it from the pipeline script
$VS/bin/vs voicesim --project P                  # is the whole film still one person?
```

- **There are exactly four voices, and `tts-stack/voices.py` is the only source.**
  Chinese: `xiaohe_max` (25.2 s donor, 0.909 against itself) and `lingxurou`
  (4.9 s, 0.840). English: `xiaohe_en` (23.9 s English donor, 0.897-0.914) and
  `lingxurou_en` (5.3 s, 0.925 only against its own sample -- same-person claims
  still need an ear check). The studio's own registry adds nothing to this: it
  reads these four, resolves the old project names through a small alias table,
  and refuses any name that is not one of them.
- **The donor's script is the language.** A Chinese donor reading English measures
  0.659 against its own voice and eats digits more often; that pairing is refused
  by the engine, not discouraged. Any cue containing Han is Chinese; a cue with no
  Han at all is English and is routed to the same person's English donor.
- **A voice is a donor clip plus its verbatim words** -- there is no speaker id and
  no description channel. Cloning from a reference measured 0.832-0.909 for one
  character across cues; a description-only prompt measures 0.395, and two
  different people reading one sentence measure 0.355, so a described voice is a
  new person per cue. `prompt_text` must be the clip's own ASR text: it enters the
  acoustic prompt channel, and one wrong word contaminates the prosody.
- **Vox has no delivery knobs**: no rate, no loudness, no pitch, no instruction
  sentence. `--style` is a label that invalidates cached takes when it changes and
  documents what the script has to do instead -- a real pause comes from a comma,
  not from a parameter.
- **A block is spoken, a cue is cut.** Consecutive cues that share a mouth and a
  language are joined into a paragraph and sent in one request (at most 4 cues and
  ~14 estimated seconds: past that the model squashes the read), then the take is
  cut back into cue files. **The cut comes from the transcript, not from the
  silences**: this model starts the next sentence almost immediately after a 。
  (upstream issue #276), so a period's pause lives in the same 100-300 ms band as a
  comma's and a dB threshold cannot tell the end of a cue from the middle of a
  clause. `faster-whisper` (small, CPU int8, under `.venv-asr`) gives per-character
  timings; the script is matched against them, the energy profile only decides the
  exact instant within +-80 ms, and each boundary records whether it matched, was
  interpolated, or was refused. When the transcript does not support the cut, the
  cues in that block are spoken one at a time instead.
- **Every line is proven against its own transcript, but only as far as a
  transcriber can prove anything.** This donor has eaten digits: 3.42 came out as
  3.2 and 「214 毫秒」 came out as garbage. So each cue's audio is compared with its
  script, and every number in the script must appear in the audio -- either as a
  value (三点四二) or as digits read out (三四二), while 三百四十二 does not count as
  a reading of 3.42. **That** test is a gate. The character-error rate is not: over
  conv-step's 13 cues, every one of them read correctly still returned 0.00-0.375
  error, because the transcriber writes homophones (核→和, 乘→成, 卷积→卷机) -- one
  correct 8-character line scored 0.500 coverage, which is precisely what a mis-cut
  would look like. So below 0.62 coverage the line is printed for the ear
  (`! cue 02: the transcript agrees ... listen`), and only a missing number or a
  slice below 0.30 coverage stops the run. Where the cut had to be *guessed*
  (boundary `interpolated`) the cue is re-spoken alone, because then there is no
  cut left to be wrong. The screen is not optional: without `.venv-asr` voicing is
  blocked rather than shipped unheard.
- **Metadata lies; the waveform does not.** The legacy Doubao path reported a
  `lead_in` off by up to 0.84 s on sentences beginning with a formula token,
  and two sentences overlapped in the delivered file. Onset/tail are therefore
  measured from the decoded waveform (`bounds.py` → `work/bounds.json`), never
  taken from the response JSON — and every downstream consumer (the timeline,
  subgate's `rate` denominator, the `bounds` rule) prefers those measured
  numbers over any metadata field.
- **A cut goes where the sound stopped.** The aligned boundary is slid to the
  quietest frame in a window that reaches further *back* (0.12 s) than forward
  (0.04 s): a cue keeps its full release, the next cue's onset is protected with a
  little air in front, and the pause belongs to the cue that follows. Pinned by
  `test_voicing.py::t_split`.
- **Pace bands, measured**: Chinese 2.0-9.0 spoken characters per second (natural
  prose runs 4.9, a formula reading 2.7-3.5), English 3.5-16.0. A take outside its
  band, or longer than the 8.4 s a card can hold, is re-requested; the same text can
  come out at 5.12 s and at 10.72 s.
- **Costs, measured**: rtf 2.7 per request with best-of-4, so a 12 s paragraph takes
  60-90 s of GPU; ~6.5 GiB VRAM with a 25 s donor, and the card is shared with other
  live windows -- which is why the client refuses to start a worker with less than
  7 GiB free instead of being silently killed. Output is 48 kHz; everything
  downstream reads audio through `mix.decode_mono(path, sr=48000)`, so never write a
  24 kHz assumption into a new tool.
- **Always hand the worker back.** Every run that asked for sound calls
  `voxctl.shutdown()` in a `finally`; 6.5 GiB left allocated is how another
  window's job dies for a reason that has nothing to do with its own script.
- **Caching**: a cue is reusable when its text, voice, donor and style hash
  unchanged -- including across a renumbering (splitting a long line shifts every
  cue after it). A block take already on disk, keyed by the exact paragraph and
  voice, is reused instead of re-paid, so a cut or screen fix downstream costs CPU
  only.
- **Do not add a second engine back.** Two synthesis stacks inside one film is the
  failure `vs voicesim` exists to catch, and it already refuses a film whose cues
  come from more than one engine/model.
