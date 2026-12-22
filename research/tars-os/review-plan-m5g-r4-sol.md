# M5-G3 plan review R4 — Reviewer 2 (codex / gpt-6.2-sol, medium)

Scope: G3 delta `478e87b..b3c7daf`. Recorded by the orchestrator from the reviewer's final message.

Round 3 store-lock and lease-budget findings: resolved.

- **[P1] The first-write fence can miss an abort already signaled** / §3 First-write fence / `disarm()` sets
  `_cancel_signal` at once, then waits for `_control_lock` (held through staging) before incrementing
  `_cancel_generation`. An abort during a blocked gate read leaves the generation unchanged, so the fence
  could authorize the first powered burst. / servo_hw.py:413, servo.py:928, servo.py:1137,
  maintenance_owner.py:1620 / Check `_cancel_signal` as well as the generation; test that case. / Verified
- **[P2] Refusal cleanup must preserve session invalidation** / §3 Fence refusal, Endings / "session enable kept,
  next cue accepted" conflicts with disable, timeout and abort ending the session. / Refusal leaves a
  still-valid session enabled; every later cue passes all gates; test disable during a blocked read. / Verified

SIGN-OFF: REJECTED — The first-write fence must observe the cancellation signal that can already be set while the cancel generation is still unchanged.

Disposition: both accepted, fixed in R5.
