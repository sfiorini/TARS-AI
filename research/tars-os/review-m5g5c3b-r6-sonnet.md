# C3b code review R6 (Sonnet)

No findings at P0 to P3. All three round 5 P3s are closed.

**(a) Round 5 P3s**
- **Oldest turn:** `core.py:2114-2119` now looks at the whole backlog, and only at turns with a row while the wait after a failed repair is active. With the old rows-only lookup put back, the test for Sol's case fails.
- **Tap test:** `test_memory_core.py` now holds both gate lookups, covering the row-less case without a wait and the case with rows during the wait.
- **Reply rule of fixed turns:** with `indexed=indexed and turn_db_id is not None` changed to `indexed=indexed`, both `NMU1` and `RV39` fail.

**(b) The changed gate**
- **Mid-turn:** the idle check after the lookup is unchanged, so a tap during either lookup still defers the run.
- **Runs without end:** I found no new path. A failed repair still starts the 10-minute wait. Once it expires, the backlog lookup gives what the old fallback gave when only row-less turns were left.
- **Backlog never running:** during the wait, turns with rows still start a run, and that run also retries the repair. After the wait, every unconsolidated turn counts again.

**(c) Thread test**
- **Second thread:** it still fails in both variants I tried. An extra thread on a later cue fails the second-cue test. A replacement thread per cue fails both the second-cue test and the one-thread test.
- **Cause:** the stated cause is right by reading the code. The test just before it calls `worker.close()` without waiting for the thread to end, so that thread can end during the next test and lower the count. Comparing thread objects is not affected by that. I did not rerun the implementer's reproduction script or the 30 repeat runs.

**What I ran:** `test_m5g5c3b_fixes6`, `test_m5g5c3b_fixes5`, `test_m5g3b2c_worker_threads` and `test_memory_core` all passed on the unchanged checkout. The switch-off changes were made in a scratch copy outside the checkout, which stayed clean. I did not run the full suite, mypy or ruff.

SIGN-OFF: APPROVED — the three round 5 P3s are closed, their tests fail when the fixes are switched off, and the changed gate and thread test show no breakage.
