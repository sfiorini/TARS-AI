# M2 P5a — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Scope `a9f9000..4c59090`. Re-ran: 927/2 skipped, ruff/mypy strict 18 files clean; reproduced P1 live.
**SIGN-OFF: REJECTED**.

## Findings
- **[P1] Cross-boot fence never resets — every reply silently dropped after an independent core
  restart.** Fence is (gen, turn) with no boot axis; core resets turn_id/generation per process; tts
  persists. After restart new reply (turn=1, gen=1) ≤ watermark → submit_synthesize False, no events
  → THINKING parks to 15 s THINK_TIMEOUT. Reproduced with real player (boot1 turn5 gen3 ok → boot2
  turn1 gen1 said=[] events=[]). Fix: scope fence to boot (reset on boot change, drop old _active) or
  order (boot, turn, generation); regression test.
- **[P2] Dropped terminal TtsDone parks reducer in SPEAKING forever (no SPEAKING timer).** sender
  discards on OSError/ConnectionError; audio has timer safety nets, SPEAKING has none. Fix: requeue
  with bounded backoff and/or SPEAKING watchdog → TurnFailed/abort.
- **[P3] `_extract_clauses` clause-1 word cap bypassed by long punctuated first sentence** — sentence
  scan runs first, so a 15–40 word first sentence goes as one clause (TTFB protection lost). Fix: cap
  first clause before sentence scan; test.
- **[P3] Core can emit a clause for a cancelled generation** — check happens before to_thread send;
  safe only because tts fences it. Re-check inside executor or reword contract.
- **[P3] control reader thread runs controller.cancel() synchronously** — contradicts "non-blocking,
  queues work" docstring. Enqueue cancel or document bounded synchronous cancel.
- **[P3] `_abort_turn` control-cancel task untracked**, may outlive shutdown.

## Caveats
Sink flakiness acceptable as carried (ack/cancel tail not re-demonstrated for the new player);
follow-up gate deadline acceptable; supersede/word-cap untested should get direct tests, word-cap
caveat understates a real precedence defect; injected transcript acceptable.
