# M5-G3b part 2c code review R5 (Sonnet)

Round 5 review of `22da244..2c006b7`: all four points are done, and I found nothing at P0 to P2.

**Finding**

- **[P3] [core.py:1272](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:1272): "A stopped core can be started again" covers only the bus and READY.**
  - **Reason:** `_shutdown_event` is still never cleared, so its other readers see a shutdown on a restarted core. That includes the loop at line 1702 and the checks at lines 2549, 3903 and 4112.
  - **Failure case:** start, stop, start on one object opens the bus, but work guarded by that event stays switched off. The robot cannot reach this, because `main()` starts core once per process. The fix list also said to leave the event alone.
  - **Fix:** narrow the docstring sentence to "a later start opens the bus again".

**(a) Each point**

1. **Shutdown during startup:** done. With `22da244`'s `core.py`, rows a, b, c, e and f fail, and d and g pass as guards. All 7 pass on `2c006b7`.
2. **Thread objects:** done. Both comparisons now use `is`, and no `get_ident` is left in the 2c tests. I did not rerun the red case with a new thread per cue.
3. **Guide sentence:** done, see (c).
4. **K2:** done. With the `not in detail` condition removed, the test fails (`assert 2 == 1`), and it passes unmutated.

**(b) Normal start, stop and restart:** I found nothing broken.
- A start without a request still opens the bus and sends READY, including after the warm-up limit runs out.
- `stop()` during startup ends the wait.
- The second `core.stop()` call on the abort path does not repeat STOPPING=1.
- The only production caller of `start` is `serve_core`, which handles the new return value.

**(c) The sentence in docs/deployment.md:** true. The receiver checks the turn and calls `refuse` before `offer`. `refuse` reports the refusal even while the worker is occupied, and only `offer` produces the worker's `busy`.

**Tests run at `2c006b7`, one file at a time, all passing:**

| Test file | Passed |
|---|---|
| `test_m5g3b2c_startup` | 7 |
| `test_m5g3b2c_worker_threads` | 5 |
| `test_m5g3b2c_outcomes` | 71 |
| `test_m5g3b2c_round2` | 140 (1 warning) |
| `test_m5g3b2c_core` | 9 |
| `test_core_loop` | 88 |
| `test_memory_api` | 142 |
| `test_web_auth` | 37 |
| `test_core_logging` | 24 |

Ruff passes on `core.py` and the new test file. I did not run the full suite or mypy, and nothing on the robot. The mutations ran on a copy in my scratchpad, and the checkout stayed clean.

SIGN-OFF: APPROVED — all four points are done and tested, normal start, stop and restart still work, the guide sentence is true, and the only remaining item is P3.
