# M5-G3b part 2c code review R4 (Sonnet)

**Round 4 review of `84e0c59..22da244`:** all six points are done, and I found nothing at P0 to P2.

**Findings**

- **[P3] [core.py:1282](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:1282): a `CoreLoop` that is stopped and then started again opens no bus.**
  - **Reason:** `_shutdown_event` is set by `stop()` and never cleared, and the new early return reads it.
  - **Reproduced:** start, stop, start on one instance gives `bus = None, started = True`, with no error. At `84e0c59`, `start` had no such check.
  - **Why only P3:** `main()` starts the core once per process, so the robot cannot reach this.
  - **Fix:** clear the event at the top of `start()`, before its first await, or return early on a flag that only the current start owns.

- **[P3] [servo.py:1814](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/servo.py:1814): no test covers "a fault is not named twice".**
  - **Reason:** I removed the `self._fault_cause[1] not in detail` condition, and `round2`, `outcomes` and `round3` still passed (214 tests).
  - **Effect:** a regression would only make the reason repeat the fault text. The write warning stays first.
  - **Fix:** in K2, assert that the error text appears once in `outcome.reason`.

**The six points**

1. **Late answer with no write:** it is now always `refused`. K24 and both K25 cases cover it, and K24 and K25 `cancelled` fail on the old source.
2. **Facts first:** the warning now survives the 128-character cut in both `last_cue.reason` and the log line. K2 and K17 assert both, and both fail on the old source.
3. **Worker reuse:** the new test finishes the first cue, requires the second offer to succeed and checks the thread identity.
4. **Guide:** the changed sentences are true. A busy cue is dropped in `TalkCueWorker.offer`, and a cue whose turn is not speaking is refused in `servo_main.py`.
5. **Row waits:** the "not sent" rows still prove their point. `last_cue_sent_monotonic` is set synchronously and checked unchanged, so a late client frame cannot hide a send. When I forced core to skip its refusal check, the "not sent" rows failed (H4, H8, G1, T2–T5, R1, N1).
6. **Warm-up:** it finishes, or hits its 5 s limit, before the bus opens and READY is sent. It does not block the loop, and it ends on stop or cancellation. The order, limit and cancellation tests fail on the old source. The limit is well inside `TimeoutStartSec=90`.

**Tests run at `22da244`, one file at a time, all passing:** `test_m5g3b2c_core`, `_round2` (140 passed, with one thread warning from a deliberate crash test), `_round3`, `_outcomes`, `_worker_threads`, `test_m5g3b2b_outcomes` and `test_core_loop`.

I did not run the full suite, mypy, ruff or anything on the Pi. Mutation experiments ran on a copy in my scratchpad, and the checkout stayed clean.

SIGN-OFF: APPROVED — points 1 to 6 are done, no "not sent" row is weakened, and the two remaining items are P3.
