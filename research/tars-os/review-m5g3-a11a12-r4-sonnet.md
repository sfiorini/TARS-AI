# Plan review A11+A12 R4 (Sonnet)

**Review of A11+A12, round 4 (fixes only, `2c985f1..7bc92b5`)**

No P0–P2 findings. Every R3 finding is resolved, I found no new blocking fault, and the changes don't contradict another section.

**R3 findings**

| Finding | Status |
|---|---|
| Sol P1: shared workers can delay the fence | **Resolved.** The server runs the fence before handing anything to a worker. If settling is then starved, writes are already fenced and the answer is `unconfirmed`, which errs on the safe side. |
| Sol P1, Sonnet P3: an already computed active frame can still be written | **Resolved.** Active frames are checked after the gate reads, and a sequence in its recovery tail is exempt. |
| Sol P2: the injury reply was triggered too widely, and missed "the robot's arm" | **Resolved.** Both of Sol's examples now come out right, as do the other listed examples. One narrow case remains (P3 below). |
| Sonnet P3: a rehearsal or qualification stopped in its tail stays powered | **Resolved** in step 3. |
| Sonnet P3: a disarmed run awaiting review counts as held | **Resolved** in step 3. |

**Is the fence safe directly in the control server?**

Yes. It takes only the small lock and the runner's lock, and neither is held across I/O:
- `SequenceRunner`'s lock covers only in-memory computation.
- Setting the cancel event needs no `_control_lock`.
- The peer check and request parsing do no blocking work.

**Checked against the code**
- **Strict writes:** `send_burst` accepts `before_write` only with `strict`. Production sets `maintenance_monitor_required=True`, so armed active frames are strict, and staging always is.
- **Refusal is not a fault:** `_step` currently treats any `BurstRefused` as a stale-sample fault. The plan says a stop refusal is not a fault and keeps the hardware checks, so the implementer has to tell the two apart. The test for a frame waiting in its gate reads covers this.
- **Staging refusal:** the fence sets the cancel signal, so the existing exception path classifies it as cancelled and doesn't latch a fault.
- **Review after the stop's disarm:** `_review` still works with the measurement preserved. `_arm` still refuses a new operation while the state is `review_pending`, as it does today after an expiry.

**Findings (non-blocking)**

`[P3]` §3 A12, "TARS's own limb".
- **Reason:** `robot` plus "at most one other word" also accepts the word "my".
- **Failure:** while idle, "Hey robot, my hand hurts, what should I do?" gets the fixed "Switch me off now." instead of the model's answer. It is harmless but unhelpful.
- **Proposed wording:** "…then at most one other word, not `my`, `his`, `her` or `their`, then arm…", with that sentence added as a test.

`[P3]` §3 A12, "TARS's own limb" (normalisation).
- **Reason:** a typographic apostrophe (’) becomes a space, so "TARS’s arm" turns into `tars s arm` and doesn't match.
- **Failure:** that utterance goes to the model, which has the body facts, instead of getting the fixed reply.
- **Proposed wording:** "Normalization first maps ’ to '."

I also read both R3 reports and searched the plan for the other references to stop, fence and review (§3, §4 and the disposition tables). This was a static, read-only review: I ran no tests and changed nothing.

SIGN-OFF: APPROVED — all R3 findings are resolved, no new blocking fault or contradiction found, and only two P3 wording points remain.
