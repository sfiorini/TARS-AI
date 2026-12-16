# M2 P3 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `2d74535..fb033a4`. Local: 808/2 skipped, tts 77 passed, mypy 15 files, ruff clean.
Round-1 disposition: P1 DSP silence FIXED; P1 cancel/respawn/abort FIXED (new P2 race);
P1 abort wedge FIXED; P2 hygiene FIXED (new P2 ack/env regressions); P3 validation FIXED (new P2
env-override regression).

## New defects introduced
- **[P2] `TARS_TTS_ACK_FILE` env override silently ignored with PiperEngine.** `PiperTtsProvider.
  __init__` sets `_ack_path = default_ack_path(voice, speaker)` whenever isinstance(engine,
  PiperEngine) (always true for main/build_tts_provider), never reading `TARS_TTS_ACK_FILE`.
  Verified: env set to tmp path → _ack_path resolved to models/ack-tars-5.wav. Fix: check
  ACK_ENV before default_ack_path; unit test.
- **[P2] `ensure_ack()` locks `_dsp_lock` before checking `_ack_pcm` and skips `reset()` when
  synthesizing.** With `_dsp_lock` outside `if self._ack_pcm is not None`, `ack_pcm()`/`play_ack()`
  block behind an active `say()` holding `_dsp_lock` in unpreemptible `synthesize_clause()`
  (100–310 ms) — breaks the ≤80 ms ack budget even when cached (reproduced blocking >100 ms).
  And when synthesizing an uncached ack, `_dsp.process(samples)` is called without `reset()` →
  un-flushed chain state from a cancelled utterance corrupts the new ack WAV.
  Fix: fast-path `_ack_pcm` under `_lock` (never held across synthesis) before `_dsp_lock`;
  `reset()` before process in ensure_ack; test ack_pcm immediate while synthesizing.
- **[P2] Concurrent `cancel()` + immediate `play_ack()`/`open()` races `say()` and `write()`.**
  (1) `play_ack()` calls `self._playback.open(sink)` before the interrupted `say()` exits →
  clears `_aborted` and spawns new pw-play; cancelled `say()` past its epoch check then writes
  its frame into the ack stream (reproduced: proc[1] got ack + 0x1111 speech). (2) In write(),
  if abort()+open() supersedes `proc` during `_await_link`, the except RuntimeError handler checks
  only `if self._aborted:` (missing `or self._proc is not proc`) → raises RuntimeError("pw-play
  exited during link wait"). Fix: add `or self._proc is not proc`; fence write() against a newer
  open (open_epoch captured on open or per-utterance playback serialization that doesn't block
  cancel); test.
- **[P3] New DSP continuity / cancel-without-flush tests don't exercise process() emission or
  un-flushed reset().** `_RESERVE_SECONDS=1.5`; the tests feed 0.5 s per clause (<1.5 s), so
  process() returns empty and only flush() emits; in the cancel test flush already ran before the
  first next(gen) (dsp._proc is None) so reset() is never exercised on a live process. Fix:
  clause durations so cumulative input >1.5 s; assert dsp._proc is not None before gen.close().

Also from deepseek R2: **ffmpeg stderr still `stderr=PIPE` undrained** (brief omitted it in R1 — not
implemented), and the restated loudness gate (≥90 % within ±1) is missed on run 1 (4/5, "Go ahead."
−14.80) while self-waived — restate to what the data supports or tune.

**SIGN-OFF: REJECTED**
