# D18 entry points — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `755d2c0..4f5acaf` + evidence 22d2a99f. Local: 1251/3 skipped, mypy 21 files, ruff clean.
**SIGN-OFF: REJECTED** — 2 P2s introduced by the fixes + 1 P3.

## Round-1 disposition
P1 dynamic sync PARTIAL; P1 ARM_EXPIRY PARTIAL; P2 replay FIXED; P2 main() state write FIXED;
P2 audio fail-soft tap-off FIXED; P3 _cancels FIXED; P3 bus ingress/paths FIXED; P3 both-off/web
FIXED; P3 spotter failure FIXED (note: arm-expiry bug bypasses latch); P3 docs/evidence FIXED.

## New defects
- **[P2] Always-on arm expiry enters the armed-hit path instead of falling through to always-on.**
  Clearing `_arm_id` inside `if self._arm_id is not None:` continues into armed push/hit block
  (lines 1579-1591) rather than the always-on branch at 1592. Verified: expiry hit emits
  WakeDetected(arm_id=None) via _disarm_locked leaving `_wake_cooldown_until_s` None (skips 1 s
  cooldown + `_wake_failures = 0`); with Fix 9 latency `_always_on_suspended=True`, expired arm still
  calls detector.push (pushes 3→4) and logs armed ERROR traceback bypassing latch/cooldown. Existing
  straddle test passed only because arm already None. Fix: check/clear expired arms BEFORE
  `if self._arm_id is not None:`; add regression tests (cooldown after expiry hit; suspended
  suppression on arm expiry).
- **[P2] `CoreLoop.start()` connect-sync is a dead no-op** — `BusServer.start()` schedules
  `_accept_loop` with zero awaits, so `_broadcast_entry_points()` at start sees 0 clients. Verified
  `len(core.bus._clients) == 0` after start(); the test passed only by manually re-calling broadcast.
  When `tap_enabled=False` (no PlayAck), audio never converges on connect/reconnect/restart. Fix:
  connect-time sync — `BusServer` on_connect callback sending EntryPointsChanged on accept, or
  audio syncs always_on_wake from core's published state.json on connect/reconnect; test
  CoreLoop+serve_audio convergence across connect/restart with tap_enabled=False.
- **[P3] Stale pre-Fix-1 runtime-toggle notes** in tars-audio.service:39-41, tars-core.service:31-33,
  STATE.md:116-118 (still say restart needed — contradicts deployment.md:111) and STATE.md line 34
  still lists 1216/1219 counts. Align.
