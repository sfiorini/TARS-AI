# M2 P5a (TTS channel + stub turn loop) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `a9f9000..4c59090`. Local: 927/2 skipped, mypy 18 files, ruff clean.
**SIGN-OFF: REJECTED** — 1 P1, 3 P2, 2 P3.

## Findings
- **[P1] Cross-boot fence lockout in `TtsReplyPlayer`** — boot_generation travels in commands, but
  `_fence_generation`/`_fence_turn` are bare global ints that survive a tars-core restart (tts is an
  independent unit). New core: turn_id resets to 0 (first=1), generation resets (first=1), new boot.
  tts drops them (`generation <= _fence_generation or turn_id <= _fence_turn`), or supersede branch
  checks bare ints. Conversely cancel_reply/cancel_turn bump fences without boot check, supersede
  accepts any higher (turn,gen) regardless of boot. Fix: scope fences by boot_generation (parse
  counter prefix so a higher boot counter advances the active boot and resets fences; richer tests
  for core restart: boot1 turn5 gen3 → boot2 turn1 gen1).
- **[P2] Cross-thread/cross-channel race in TtsReplyPlayer** — cancel clears `_active` under lock,
  releases, then calls `controller.cancel()` → a new reply accepted in between is aborted;
  play_ack(turn_id) unscoped clears `_active` without turn check → delayed PlayAck(old_tid) can kill
  a newer live reply. Fix: reject stale play_ack (turn_id < fence/active), serialize cancel vs new
  synthesis or player-owned controller generation; threaded tests.
- **[P2] `_extract_clauses` splits mid-stream on chunk-trailing `.!?…` (i+1==len(rest))** →
  emits standalone "."/"..." clauses; punctuation-only clause → 0 frames → `TurnFailed
  ("produced no audio")`. Fix: require following whitespace or wait for stream end; never emit
  punctuation-only clauses; tests for "…" and "3.14".
- **[P2] Zero coverage on supersede branch and `_extract_clauses` word-cap branch** — no direct or
  indirect tests; untested supersede concealed the missing boot check (P1). Add direct unit tests.
- **[P3] `_abort_turn` skips control-channel cancel after `_run_turn` exits (during SPEAKING)** —
  clears active turn too early; untracked cancel tasks; TtsControlClient no _closed guard (late
  cancel reconnects socket). Fix: retain live (turn,generation) through THINKING/SPEAKING; track
  tasks; idempotent close.
- **[P3] hygiene:** core.main builds llm provider before _configure_logging (refusal unlogged);
  serve_tts starts control before set_event_sink (startup drop window); per-clause ffmpeg respawn
  (TtsController.say flush→close each clause); deployment.md omits --stdin; test_tts_channel.py:188
  `if False else None`.

## Caveats
Sink flakiness accepted for P5a carried to P6 — BUT explicit hazard: TtsDone gates on last-frame
written and pw-play accepts bulk writes unpaced → on a multi-second P5b reply FOLLOW_UP 4 s window
starts/expires while still speaking unless P6 fixes pacing. Follow-up gate deadline accepted.
Supersede/word-cap untested NOT acceptable. Injected transcript accepted for P5a.
