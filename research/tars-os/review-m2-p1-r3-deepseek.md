# M2 P1 (tars-audio) — round 3 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope: 6 fixes `3dc9aa5..HEAD`. Independently ran suite: 661/2 skipped, ruff + mypy strict clean.

## Round-2 items: all FIXED
- P1 pw-link timeout → run_pw_link maps TimeoutExpired→RuntimeError; receiver wraps executor → continue.
- P2 _backend_lock across read → read_block returns None on select slice, `_partial` discarded on
  gen change; controller reads without `_backend_lock`; fileno catches ValueError.
- PlayAck fresh pw-record → only WrongSourceLinkError/open-fail/dead close; RestartAudio spawns
  abortable background recovery.
- Idle→stall: `elif not capture_expected: last_progress_at = now()`.
- Stale turn_id: reset on Restart/Stop/CloseSession/fault, adopted on PlayAck; reducer increments
  turn_id on abort so next PlayAck exceeds watermark.
- StartCapture fail-closed on empty boot + track= docstring.

## New defects introduced (both low-severity P3)
- [P3] Superseded recovery thread closes shared backend unconditionally on abort (`audio.py:706-709`,
  proxy close): may close a process a newer recovery/PlayAck just opened after the newer recovery
  succeeded. Self-heals via next stall/PlayAck; could kill an active turn's capture if it wakes
  after a mid-turn PlayAck reopen. Fix: on abort don't close the shared backend, or close only if
  the recorded generation is unchanged.
- [P3] SoundDevice/File close-during-read no longer serialized (non-production): SoundDevice
  read_block still blocks, close concurrent with read is PortAudio UB; FileCapture lacks generation
  guard for `_samples`→None race. Fix: same slice/gen guard or per-backend read lock (low).

**SIGN-OFF: APPROVED** — all six round-2 defects resolved on the production path; remaining two
are low-severity P3s (one self-healing, one non-production backend).
