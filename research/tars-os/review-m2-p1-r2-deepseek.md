# M2 P1 (tars-audio) — round 2 delta, opencode/deepseek-v4.1-flash-free (variant high)

Scope: fixes only `ca7305e..HEAD` (10 commits). Verified: 649/2 skipped laptop, 651 Pi, mypy/ruff clean.

## Round-1 status
- P1 silent deafness — **PARTIAL** (fault wrapping, AudioStall, no-progress stall, close-before-join
  present; but `_backend_lock` held across blocking `read_block` → silent pw-record wedges both —
  new defect P2 below).
- P2 retry vs ATTENDING — **FIXED**; P2 heartbeat — **FIXED**; P2 missing tests — **FIXED**.
- P3: per-PlayAck assert FIXED; pre-roll from startup FIXED; sample_idx reset FIXED; CloseSession
  teardown+bound FIXED; `_seq`/`isascii` FIXED; docs FIXED.
- **NOT FIXED (unchanged, round-1 P3s):** AEC-chain assertion existence-only; per-block decimation;
  `StartCapture` boot-gen fail-closed; sender requeue.
- ADJ-2 **PARTIAL**: `track=False` only on ≥3.13; on 3.12 the kwarg is omitted and pre-3.13
  `SharedMemory.__init__` also registers attaches unconditionally, so the docstring claim "readers
  were never tracked" is wrong and the unlink-on-reader-exit race remains on 3.12.

## New defects introduced by the fixes
- **[P1] `pw-link` timeout raises uncaught `subprocess.TimeoutExpired`, killing the bus effect loop.**
  `run_pw_link` documented to fail closed, but `TimeoutExpired` is not OSError/RuntimeError, so it
  escapes `run_pw_link` and every caller's except; on PlayAck it escapes `handle_effect` via
  `run_in_executor`, killing `receiver()` with no log (audio stops handling all bus effects), and in
  startup escapes `open_at_startup`/`main` crashing the process. Lowering 10 s→1.0 s made it far
  more likely. Probe: `issubclass(TimeoutExpired, OSError)` False; `handle_effect(PlayAck)` with a
  timing-out link_runner propagates TimeoutExpired instead of returning AudioNotReady.
  Fix: catch TimeoutExpired in run_pw_link → RuntimeError/LinkAssertionError; wrap
  `run_in_executor(controller.handle_effect, eff)` in receiver(); add hanging-link_runner test.
- **[P2] `_backend_lock` held across blocking `read_block`; live-but-silent pw-record wedges shutdown
  and defeats stall detection.** `_read_backend_block` holds the lock for the whole read; a live
  process producing no bytes blocks forever → shutdown/PlayAck verify wait on the lock; 2 s
  no-progress AudioStall never fires. Probe: fake pw-record sleeps without writing — after 3 s both
  reader thread and `shutdown()` still blocked. Fix: don't hold `_backend_lock` across the blocking
  read (backend generation lock / swapped proc handle lets close() terminate the child);
  read_block total deadline returning None; controller-level test (silent backend in thread;
  assert shutdown returns and AudioStall fires).

**SIGN-OFF: REJECTED** (these two new defects).
