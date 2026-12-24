# Code review G3b1 R10 (Sonnet)

**Round 10 review, `20c5c7e..871c428`.** No P0, P1 or P2 findings, but two round-9 P3 points are not fully closed. One of them is binding decision point 2.

**1. Round 9 findings**

| Finding | State |
|---|---|
| Sol P2: a timed-out probe reported as a plain detection | Closed. Both sites use `_throttle_fault_text`, and both facts are named. |
| Sonnet P3: probe expiry answered with "operation" wording | **Not closed** on a normal path. See the first finding. |
| Sol and Sonnet P3: the text of a raised abort was dropped | Closed by `Seen.reply`. |
| Sol P3: the source-scan exemption applied to every file | Closed. |
| Sol P3: status-first rows did not assert inside the wrapper | Closed for the protection rows. **Not closed** for the late-readback rows. See the second finding. |

**2. Decisions:** none changed. The throttle condition is still `detected or unreadable`, and the `sample_now` path still decides on its own return value. The holder kind in `_disarm()` only reaches the expiry wording, through `_disarm_text` and `_fault_text`.

**3. Texts:** the throttle texts are correct for all four combinations. The one wrong text I found is the first finding.

**Findings**

`[P3]` [maintenance_owner.py:2661](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2661): the probe wording needs `prepared is None`, but `self._prepared` is never reset to `None` after its first assignment.
- **Effect:** once any arm or talk cue has run in the process, a later probe still gets the "operation" wording.
- **Reproduced:** arm and run, abort, start a probe, expire its lease, then `disarm`. The holder and latch read `probe operator lease expired`, but the answer reads `operator lease expired`.
- **Why the test passes:** `test_an_operator_disarm_after_a_probe_expiry_names_the_probe` starts on a fresh owner, where `_prepared` is still `None`.
- **Severity:** wording only, as in round 9. The answer is still an error and names the expiry. It does mean decision point 2 is not met in normal use.
- **Fix:** clear `self._probe` in the talk commit (around line 2188), as the maintenance commit already does, and choose `"probe" if probe is not None else "operation"`. A stored probe is then always newer than any stored operation. Testing only `_holder_finished(prepared)` would be wrong when a talk cue ran after a probe.
- **Test:** add an earlier finished operation before the probe.

`[P3]` [test_m5g3b1_outcomes.py:834](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_outcomes.py:834): `status_then_fail` still calls `status()` and raises without asserting that the holder took the write error.
- **Effect:** the late-readback rows can pass when only a poll after the failure set the text. There is no product fault behind this.
- **Fix:** record the holder's failure, the latch and `disarm_failed` after `status()`, and assert them in the test thread. An assert inside this wrapper could be swallowed with the deliberate readback error.

**4. Other tests:** the reviewer's-order throttle tests reach the positive-then-timeout moment at both sites. The four-way table checks the exact text at each site. The new assertions in the protection rows are not vacuous: a failure inside the wrapper would also change the row's final result.

**Checked:** `test_m5g3b1_cause_texts.py`, `test_m5g3b1_disarm_words.py` and `test_m5g3b1_outcomes.py` passed (93 tests). The reproduction ran from my own scratch directory, and the checkout is still clean. I did not run the full suite, mypy, ruff or anything on the Pi.

SIGN-OFF: APPROVED — the round 9 P2 is closed with no decision changed; two P3s remain, including the probe wording in `_disarm()`, which does not work after any earlier operation
