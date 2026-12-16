# M2 P6 — round 2 delta, antigravity/gemini-4-hydrogen (xhigh)

Scope `be3f580..bb10b1a`. Local: 1094/3 skipped, mypy 19 files, ruff clean; targeted 263/263;
bus test 6/6. (One flake on untouched FileCaptureBackend test while another pytest ran concurrently.)
**SIGN-OFF: REJECTED** — Fix 2 (writer thread) introduced 2 P2 + 2 P3.

## Round-1 disposition
P1 tail guard FIXED; P2 pacing **PARTIAL** (new defects below); P2 soak audit FIXED; P3 units check
FIXED; P3 empty finish_reason FIXED; P3 abort test FIXED; P3 flake/docs FIXED.

## New defects introduced by fixes
- **[P2] `PwPlayBackend.drain()` drops queued audio instead of draining it.** drain() bumps
  `_fence_gen += 1`, clears `_wr_items`, closes proc.stdin before writer consumes queue — used by
  `main()` --say/--ack (which has no wait_idle()). Verified: 0 of 48000 bytes on stdin. Fix: drain
  waits for pacing queue to finish (bounded) then fences/clears/closes; direct write()→drain() test
  without wait_idle.
- **[P2] `write()` enqueue-loop omits fence check before appending after lock release / backpressure
  wait.** fenced checked only when queue full (>=200). (1) open() reuse during backpressure
  (`_open_epoch` advances, proc/fence_gen unchanged): old-epoch write appends stale chunks written
  with epoch=None into new utterance (verified 197760 of 201600 bytes leaked, 206 chunks past 200).
  (2) abort()/close() during backpressure: write wakes, sees len<200, skips fenced, re-enqueues
  aborted chunks and spawns live writer thread post-abort (verified len 45, thread alive). Fix:
  acquire _lock then _wr_cond on every enqueue attempt, re-check fenced before appending or starting
  _wr_thread, release _lock before _wr_cond.wait.
- **[P3] Live pw-play crash mid-playback swallowed in `_paced_writer_loop` → TtsDone.** BrokenPipeError
  raises RuntimeError caught/logged in writer loop without latching; audible_end() None →
  _wait_audible_tail returns True immediately → TtsDone (previously TurnFailed). Fix: latch async
  live-proc write errors (cleared on open/abort); check/raise on write()/audible_end()/wait_idle()
  or expose failure check to TtsReplyPlayer.
- **[P3] p6_soak.py observer listens on recv_effect() for AnchorSet/GateResult — never broadcast as
  effects** (Event subclasses rejected by decode_effect). Dead code; live proof came from audio.log.
  Remove dead branches or parse audio.log; align evidence §6 with §11.
