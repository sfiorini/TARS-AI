# M2 P3 — round 2 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope `2d74535..fb033a4` (5 fixes). Re-ran suite: 808/2 skipped, tts 77 passed, mypy/ruff clean.

## Round-1 disposition
- P1 DSP silence injection — FIXED (no pad in pipe; reserve-based process(); flush EOF-drain/discard;
  reset on cancel; real-ffmpeg multi-clause/multi-utterance tests; Pi re-measure −16.06/−16.00).
- P2 abort-tail claim — FIXED (retracted/restated sink-side unmeasured, deferred P6).
- P2 abort wedges explicit generation — FIXED (`_aborted_gen`; tests both directions).
- P2 concurrent cancel / 2.0 s abort — FIXED (lock + abort epoch; SIGKILL ≤100 ms reap; tests).
- P3 bundle — **PARTIAL**:
  - **ffmpeg stderr NOT FIXED** — still `stderr=subprocess.PIPE` undrained (`tts.py:975`); only
    closed at teardown. The round-2 brief's claim "drained/DEVNULL" is not in the code. Residual
    P3: ~64 KB stderr blocks ffmpeg → 15 s stall timeout. Fix: `stderr=DEVNULL` or drainer thread;
    correct evidence §8.
  - **Loudness gate PARTIAL** — restated ≥90 % rule is missed on run 1 (4/5 = 80 %, "Go ahead."
    −14.80) while the text self-waives it. Restate criterion to what the data supports or tune.

New defects: none (P1/P2 fixes correct).

**SIGN-OFF: REJECTED** — claimed ffmpeg stderr fix absent; restated loudness gate missed on run 1.
