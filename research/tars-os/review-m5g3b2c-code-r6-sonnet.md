# M5-G3b part 2c code review R6 (Sonnet)

**Round 6 review of `2c006b7..2bf9364`: no findings at P0 to P3.**

**(a) Each point is done**
1. **Earlier start ending late:** [core.py:1308](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/core.py:1308) now clears `_startup_request` only if it still holds this start's own request, compared with `is`. Row h fails when the guard is removed and passes at head.
2. **Bus opening briefly:** rows a, b, c, d and h now record every `BusServer.start` call and require none. With the abort check moved behind `BusServer.start()`, all five fail. Row f fails under that change too.
3. **Docstring:** it now says "A later start opens the bus again", which matches the code. `_shutdown_event` is still never cleared, and the sentence no longer claims anything about it.

**(b) Normal start, stop and restart**
I found nothing broken:
- A start on its own still clears its own request.
- `stop()` still sets whatever request is in the slot.
- A new start is refused until `stop()` has reset `_started`, and by then `stop()` has already set the earlier request.
- Rows e, f and g pass, so restarting and a normal start past the warm-up limit still open the bus.

**What I ran**
- At head, one file at a time, all passed: `test_m5g3b2c_startup` (8 tests), `test_core_loop` and `test_m5g3b2c_core` (9 tests).
- Ruff is clean on `core.py` and the startup test file, and `git diff --check bb63032 HEAD` passes.
- Both mutations ran on copies in my scratchpad, and the checkout stayed clean.
- I did not run the full suite or mypy, and nothing on the robot.

SIGN-OFF: APPROVED — all three points are done, the new and tightened tests fail without the protection they cover, and normal start, stop and restart still work.
