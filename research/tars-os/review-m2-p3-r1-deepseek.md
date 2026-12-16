# M2 P3 (+P3b+addendum) — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Scope: 11 commits `398e801..2d74535`. Verdict: **SIGN-OFF: REJECTED**.

## Findings
- **[P1] DSP pipe injects ~1 s of silence before every clause after the first, and before the
  first clause of every utterance after the first.** `_PAD_SECONDS=1.0`; `target = (written_in -
  pad_n)*ratio` reads back everything except the *most recent* pad — previous pad never consumed →
  each subsequent process() returns [≤1 s silence][new clause]. `flush()` leaves `extra_n` (1 s)
  unread → next utterance's clause 1 starts with 1 s silence. Reproduced with `anull` and the real
  chain minus rubberband: durations 0.5 → 1.5 → 1.5 s, utt2 clause 0 also 1.5 s; gaps at clause
  boundaries. Only real-ffmpeg test is single-clause + flush, can't catch it. Fix: discard pad
  output (pending_discard counter or read+drop between clauses/flush); multi-clause AND
  multi-utterance real-ffmpeg test asserting duration ≈ sum and no gap.
- **[P2] "Abort tail bounded by construction" is false** — measured 2.0 s abort (SIGTERM ignored →
  SIGKILL) in the path; `abort()` bound is ~4 s (2+2). Fix/bound now (SIGKILL immediately or short
  terminate timeout then kill) and restate claim as unmeasured.
- **[P2] `abort()` + explicit `generation` permanently fences the stream** — `_aborted` cleared only
  when synthesize(generation=None); harness passes explicit gen; P5 will too. Fix: clear on first
  matching-generation call, test.
- **[P2] `TtsController`/`PwPlayBackend` not safe for concurrent cancel/abort vs say** — `_alive()`
  check then `self._proc.stdin` can race to None → AttributeError not caught; abort blocks up to
  4 s. Fix: lock `_proc`, catch AttributeError, bound abort, concurrency test.
- **[P3]** ffmpeg stderr piped never drained; loudness gate met on medians not universally (~97 %);
  cached ack not invalidated on voice/speaker change + `models/ack.wav` untracked artifact in
  tracked dir; `limiter_auto_level` coerced with `bool()` not validated; `segment_clauses`
  remainder of over-long first sentence unbounded (benign while barge-in off).

## Deviations
1 DSP v5 — ACCEPTED (loudness nuance P3). 2 abort tail — **NOT ACCEPTED as stated** (fix bound +
restate as unmeasured; deferral to P6 defensible only after). 3 GPL boundary — ACCEPTED (verified no
piper imports outside tts.py). 4 TARS.onnx committed — ACCEPTED. 5 speaker — ACCEPTED. 6 warm-up/RSS
— ACCEPTED. 7 not deployed — ACCEPTED.
