# M1 closure — round 1 review, antigravity/gemini-4-hydrogen (thought_level xhigh)

Verdict: **REJECTED** — G3's `BusServer.broadcast` introduces three defects; G1/G2 guards incomplete.

## P1 (all verified, reproduced)
1. **`broadcast` closes client sockets without cancelling `_WAITERS` → fd-reuse deadlock.**
   `_send_one` catches `(OSError, ValueError)` and closes `entry.sock` without
   `_cancel_fd_waiters(loop, fd)`; `_handle_conn` stays suspended in `_wait_ready` forever
   (`active_connections` stuck), and a later client reusing the freed integer fd hangs.
   Reproduced: subprocess client waiting on fd 7 received `[]`.
2. **A slow/non-draining client stalls `broadcast()` for 5 s, past `ATTENDING_MS` (1.5 s).**
   `_broadcast_effects` awaits `bus.broadcast` per effect sequentially; `Tap` emits 7
   `CancelTimer` before `PlayAck`; one client that stops draining means `PlayAck` to healthy
   clients is delayed beyond the ATTENDING deadline.
3. **Concurrent `_broadcast_effects` tasks interleave/reorder effect batches.**
   One task per `_apply_effects`; `entry.lock` serializes frames only. Reproduced:
   `Tap #2`, `ModeSet(LOCKED)` interleaved (`[CancelTimer(Tap#2), PublishState(ModeSet), CancelTimer×6...]`).

## P2
4. **`CoreLoop.stop()` tears down main's logging handlers before `main` logs failures.**
   `stop()` calls `_teardown_logging(self)` unconditionally; a `serve_core` exception then
   reaches `except Exception: log.exception("tars-core failed")` with handlers gone → record
   never lands in JSONL. Reproduced with `RuntimeError("boom")`.
5. **`create_app()` still permits unwired / half-wired split-brain.** Only 2 test sites use it
   unwired; half-wired (`mode_source` xor `mode_sink`) returns 200 with a stale or dead mode.

## P3
6. `paths.state_dir()` (`TARS_STATE_DIR`) unused by core's state/generation defaults.
7. `_CoreContextFilter.filter()` reads `core.world` twice (pairing across a transition);
   `serve_core` calls `core.start()` outside its try/finally.

## Merge note
- Both reviewers flagged: effect-batch ordering (deepseek P3-3 f), create_app fallback
  (deepseek P3-2), logging teardown (deepseek P3-7), bind-failure record
  (deepseek P3-1). Hydrogen rated them higher and had reproductions.
- **CONTENTIOUS:** deepseek signed off APPROVED; Hydrogen rejected with reproductions.
  Hydrogen's verified reproductions win — fixes required.
