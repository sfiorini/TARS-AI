# M2 P6 — round 3 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `bb10b1a..df39be4` + TARS-AI 037d0b5b. Local: 1100/3 skipped, mypy 19 files, ruff clean;
targeted 132 passed; 6 fix tests ×3, armed-wake test ×5.
**SIGN-OFF: APPROVED** — all round-2 findings FIXED; 4 new P3s only:
- [P3] `_paced_writer_loop` generic `except Exception` sets `_writer_error` without `_proc=None`/
  `_pace_due=None` cleanup → probe with `proc.stdin=None` mid-write: write() returned normally,
  proc stayed populated and was reused by open() (does not trigger on real BrokenPipe/OSError/
  ValueError which _write_chunk handles). Fix: clear proc/pace_due under lock in that handler when
  not aborted and proc/gen current.
- [P3] `TtsController.playback_error()`/`TtsReplyPlayer._playback_error()` catch Exception → None,
  contradicting the docstring ("NOT swallowed"); PwPlayBackend itself never raises. Fix: return
  RuntimeError or fix docstring.
- [P3] test_armed_wake_anchor_and_gate_over_bus waits for LISTENING without Source.WAKE → wake hits
  on speech (rms 0.35) not silence; fix wait for `LISTENING and source is Source.WAKE`.
- [P3] parse_audio_log sim_min/median/max over all evaluated verdicts not match-only (synthetic
  mismatch -0.050 leaked into sim_min); recorded §11 run unaffected.
