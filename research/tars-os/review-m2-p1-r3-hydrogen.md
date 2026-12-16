# M2 P1 (tars-audio) — round 3 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope: `3dc9aa5..HEAD`. Checks: mypy strict 13 files clean, ruff clean, audio tests 63 passed,
full suite 661/2 skipped.

## Round-2 disposition
- P0 _backend_lock deadlock — FIXED
- P1 TimeoutExpired — FIXED
- P1 post-RestartAudio PlayAck killing fresh pw-record — **PARTIAL** (unfenced proxy + recovery
  lifecycle introduce two P1 races below)
- P2 idle→stall — FIXED; P2 stale turn_id — FIXED; P3 leftovers — FIXED

## New defects introduced
- **[P1] Superseded or timed-out `_recover_capture` closes a newer healthy backend.**
  `_LockedBackendProxy.close()` calls `_close_backend()` unconditionally with no
  `gen == _recovery_gen` check; `_recover_capture`'s exception handler can clear `_backend_open`
  on a fresh PlayAck-opened process. gen=1 sleeping/blocked while gen=2 opens, links, exits →
  gen=1's abort/reopen/remaining<=0 closes gen=2's live backend; capture_expected False → loop
  refreshes last_progress_at → no AudioStall ever. Also timed-out gen clears `_backend_open=False`
  on a fresh still-linking PlayAck process.
  Fix: bind gen to proxy — open()/close() verify `gen == _recovery_gen and not _shutting_down
  and not _faulted` under `_lock` (raise LinkAssertionError when aborted); check abort() before
  closing in reopen/remaining<=0; drop redundant `_backend_open = False` in the except block.
- **[P1] `_recover_capture` can spawn `pw-record` after `shutdown()` or while `_faulted`.**
  `_open_backend()` / proxy.open() don't check `_shutting_down`, `_recovery_gen`, `_faulted`;
  `_enter_fault_locked()` doesn't bump `_recovery_gen`. Race: abort returns False → shutdown sets
  `_shutting_down` → `_open_backend()` spawns pw-record post-shutdown. And after `_enter_fault_locked`
  sets `_faulted` + closes, an active recovery thread sees not is_alive(), reopens, sets
  `_backend_open/_linked=True` while loop is parked on faulted.
  Fix: `_recovery_gen += 1` in `_enter_fault_locked()`; guard `_open_backend()` against
  `_shutting_down`; fence proxy.open() on gen/`_faulted`/`_shutting_down`.
- **[P3] FileCaptureBackend lacks close-during-read guard** (pace=True sleep then subscript None →
  TypeError → AudioStall); PwRecordBackend.read_block returns pre-close partial bytes after EOF
  break without re-checking generation.

**SIGN-OFF: REJECTED** — Fix 3's unfenced `_LockedBackendProxy` and recovery lifecycle introduce
P1 races (superseded/timed-out recovery closes healthy replacement; reopen after shutdown()/fault).
