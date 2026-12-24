# Code review G3b1 R9 (Sonnet)

**Code review M5-G3b1, round 9 (`20c5c7e` against `0fd48ed`)**

No P0, P1 or P2 findings. There are two P3s.

**1. Round 8 findings: closed in the code**

| Finding | How it is closed |
|---|---|
| Stopped or aborted holder reported a failed disarm after a verified one | The holder now gets its text from `_fault_text`. |
| Status poll froze the write error before the readback failed | `status()` now gives suspended and slot holders the disarm text, without changing their state. |
| Health read set `disarm_failed` | The handler is split. The flag is set only when `verified_clean_stop` raises. |
| Both voice-start handlers reported a false failure | Both use `_disarm_text`, so the real cause is kept. |
| Expiry callbacks in `disarm_pending` | Both use `_fault_text`. |
| Throttle warning and second lock acquisition | One `snapshot` now drives the decision, the warning and the cause. |
| Talk first-write abort rows | They wait on `_cancel_signal`, which `arm()` clears beforehand. |
| Status-first protection rows | They now assert that `status()` ran inside the readback. |
| Probe expiry wording | Closed for abort. One path remains (first P3). |

**2. Behaviour**
I found no change to state transitions, releases, disarms, protection checks or locks.
- **Throttle:** both the frame and power-stage decisions are the same boolean expressions as before. The `sample_now` path still decides on its own return value.
- **Split handler:** the fault, uncertainty, health publish and early return are the same. The only owner code that reads the flag chooses text, and in `_disarm_text` the faulted condition takes the same branch anyway.
- **New lock reads:** `_fault_text` takes `_control_lock`, sometimes under the owner lock. That order already exists in `status()` and the first-output guard. The new loop-thread calls are re-entrant or take no new order.
- **Delay:** I found no new caller that can wait on a blocked write while it holds up a stop, disarm or latch. The talk completion timeout correctly avoids the lock.

**3. Texts**
I found no wrong or empty text apart from the first P3.

**Findings**

`[P3]` [maintenance_owner.py:2660](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2660): `_disarm()` always asks for the "operation" wording.
- **Case, reproduced:** a probe's lease expires, then the operator sends `disarm`. The holder and latch read "probe operator lease expired", but the raised answer reads "operator lease expired".
- **Impact:** wording only. The answer is still an error and names the expiry.
- **Fix:** pass `"probe"` when `prepared is None and probe is not None`, choosing by whichever holder is current.

`[P3]` [test_m5g3b1_outcomes.py:264](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_outcomes.py:264): `_abort_answer` reduces the raised error to `"raised"`.
- **Gap:** the generic "disarm failed" check never sees the text of an answer. It covers only the holder failure and latch.
- **Impact:** no product fault behind it. The source scan and the R6 tests cover the current texts.
- **Fix:** keep the exception message in `Seen` and include it in the generic check.

**4. Tests**
`outcomes`, `disarm_words`, `cause_texts` and `r6_abort_disarm` pass. In a throwaway copy, I made three mutations, and the new rows caught each:
- **Removing the status-readback fix:** both status-readback rows failed.
- **Restoring a literal disarm text on stopped holders, split to evade a plain grep:** all eight in-flight rows and the health-read row failed.
- **Making `_disarm_text` use `_fault_text` only when the flag is set:** both voice-start cause rows failed.

I did not run the full suite, mypy, ruff, the schedules or anything on the Pi. The checkout is unchanged.

SIGN-OFF: APPROVED — the round 8 P2s are closed in the code with no behaviour change; only two P3 wording and test-strictness points remain
