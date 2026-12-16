# M2 P5a — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `4c59090..887e99e` (7 fixes). Local: 954/2 skipped, mypy 18 files, ruff clean.
Round-1 disposition: P1 boot fence FIXED; P2 cancel/PlayAck races **PARTIAL** (new P2s below);
P2 clause extractor FIXED; P2 dropped TtsDone FIXED; P2 supersede tests FIXED; P3 abort hygiene
FIXED; P3 hygiene FIXED.

## New defects introduced by fixes
- **[P2] Unscoped `PlayAck` turn fence locks out wake/tap acks after core restart.**
  Fix 2 added `turn_id < _fence_turn` / `< _active[0]` to `TtsReplyPlayer.play_ack`, which runs on a
  boot-less bus `Effect` (`PlayAck`) before any control command advances `_boot_gate_locked` on a new
  boot. Reproduced: Boot1 completes turn 5 (_fence_turn=5); restarted core emits PlayAck(turn_id=0,
  ack_id=1) → dropped (writes unchanged), keeps dropping for turns 0..4 until a turn reaches
  THINKING. Fix: reset stale-boot PlayAck fences on bus reconnect in serve_tts, or core boot-init
  command on the control channel at CoreLoop.start(), or carry boot_generation on PlayAck.
- **[P2] `_work_loop` drops `ack_token` on dispatch → ack unprotected against delayed cancels.**
  play_ack() enqueues ("ack", (turn_id, ack_id, ack_token)) but _work_loop calls `_play_ack_item()`
  without `*args` → cancel_token=None always; also enqueues before cancel_token(old_token).
  Reproduced: delayed cancel_token(1) aborted playback (pb_aborted incremented). Fix:
  `_play_ack_item(*args)`; call `cancel_token(cancel_token)` before enqueue in play_ack().
- **[P3] `cancel_token` aborts playback when `_say_token is None` even after a newer token ran** —
  say/play_ack reset `_say_token=None` in finally; delayed old cancel sees None and aborts a newer
  reply's later clause / newer ack. Reproduced. Fix: high-water `_max_token` under `_epoch_lock`,
  reject `token < _max_token`.
- **[P3] `_speaking_watchdog` → `_fail_turn` clears active turn before CancelLLM arrives** →
  `_abort_turn` skips `stream.abort()`/`_turn_task.cancel()`. Reproduced: stream_aborted False.
  Fix: abort stream + cancel task in `_fail_turn` (or run `_abort_turn` before clearing).
