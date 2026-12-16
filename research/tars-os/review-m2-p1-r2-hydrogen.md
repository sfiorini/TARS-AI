# M2 P1 (tars-audio) — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope: fixes `ca7305e..HEAD`. Local verification: ruff/mypy clean, pytest exit 0 (2 skips macOS).

## F1–F9
- F1 CloseSession OOM — **FIXED**
- F2 EpochSource track=False — **FIXED** (test vacuous macOS, verified Pi py3.13)
- F3 PlayAck retry/ATTENDING/pre-roll — **PARTIAL** (TimeoutExpired uncaught; post-RestartAudio
  PlayAck kills pw-record at 150 ms)
- F4 backend thread safety — **PARTIAL** (`_backend_lock` deadlock; false/dropped stalls)
- F5 resume detector reset — **FIXED**
- F6 keep-alive link — **FIXED**
- F7 epoch hygiene — **FIXED**
- F8 tests — **FIXED**
- F9 docs/JSONL — **FIXED**

## New defects introduced by fixes
- **[P0] `_backend_lock` deadlocks `shutdown()`, `PlayAck`, `RestartAudio` against
  `PwRecordBackend.read_block()`, defeats `stall_after_s`.** `_read_backend_block` holds the lock
  for the whole read; `read_block`'s select-timeout with `proc.poll() is None` does `continue`
  rather than returning None; a live-but-silent pw-record holds the lock forever → shutdown hangs
  before join, no AudioStall, `_verify_capture_fast` cleanup / RestartAudio deadlock on the lock.
  Also `proc.stdout.fileno()` outside `self._lock` risks ValueError.
  Fix: read_block returns None on a select-slice timeout (retain partial bytes, clear on
  open/close), or avoid holding the lock across read with `os.dup` inside `self._lock` and catch
  `(OSError, ValueError)`; controller test: silent backend in thread → shutdown returns + AudioStall.
- **[P1] `run_pw_link` doesn't catch `TimeoutExpired`** (same as deepseek P1) — 3dc9aa5 added
  timeout=1.0 but only catches OSError; TimeoutExpired derives from SubprocessError. Fix: catch
  `(OSError, subprocess.SubprocessError)` → RuntimeError; add test.
- **[P1] Post-`RestartAudio` / post-startup-failure `PlayAck` permanently kills `pw-record` before
  PipeWire links it.** RestartAudio closes backend and never reopens; next PlayAck opens (sleeps
  0.15 s) then single assert fails (pw-record takes 0.5–1 s) → closes, AudioNotReady every time.
  Fix: background/capture-thread ensure_capture_linked recovery on RestartAudio (not holding
  `_lock` across polling); in `_verify_capture_fast` don't close a freshly opened process on
  transient "not yet linked" (close only on WrongSourceLinkError, dead process, open failure).
- **[P2] `run_capture_loop` doesn't reset `last_progress_at` while `capture_expected` is False** →
  false AudioStall on reopen after idle ≥ stall_after_s. Fix: refresh when not capture_expected.
- **[P2] Stale `_turn_id` retained after `RestartAudio`** → subsequent pre-capture AudioStall
  emitted with old turn_id, dropped by reducer as duplicate (`last_stalled_turn_id`). Fix: save
  turn_id before teardown in `_enter_fault_locked`; reset `_turn_id=0` on RestartAudio/CloseSession
  and/or set from PlayAck.

**SIGN-OFF: REJECTED** — Fixes 3 and 4 introduce a `_backend_lock` deadlock, an uncaught
`TimeoutExpired` crash, and broken RestartAudio/post-failure PlayAck recovery.
