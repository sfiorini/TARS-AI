# Plan review A11+A12 R5 (Sonnet)

I checked both R4 findings against the diff and the code. Both are resolved, and I found no P0–P3 findings.

**1. R4 findings**
- **Injury reply firing on unrelated clauses (Sol P2):** resolved. The injury now has to be attributed to TARS's limb within one sentence. "I hurt my arm. Can you move your hand out of the way?" no longer matches, and neither does the comma version.
- **"Hey robot, my hand hurts" and the ’ apostrophe (Sonnet P3):** both resolved. `my` and the other possessives are excluded, and ’ becomes ' before other characters are stripped.
- **A run stopped in its tail reviewed as success (Sol P2):** resolved. It is marked aborted in the same atomic step that answers `recovering`. The tail has to finish before review is possible, so the mark exists before any evidence is written.

**2. New faults or contradictions**
- **Evidence:** `_append_evidence` reads `prepared.aborted` and writes `aborted`. `movement_store` accepts that outcome and counts only `success` towards approval. A failed recovery readback still ends as a fault or `failed`.
- **Runner:** "moves on unchanged" fits `SequenceRunner`. Marking the run touches only memory under the runner's lock, so the fence still takes no owner, store or control lock.
- **Voice and test plays:** a tail stop now ends them as `aborted`, as `_abort` already does today. `status()`, `_voice_release` and core already handle that state.
- **Repeat stop:** a second stop in the tail marks the run again with no further effect, which fits step 4's `finishing`.
- **Limb rule:** some likely sentences still miss, such as "you're hurting me" or "your arm is on my foot and it hurts". These go to the model, which has the switch-off instruction. Some harmless sentences match, such as "does your arm hurt", and only produce a needless "Switch me off now." Neither is unsafe.
- **Plan text:** the status line and disposition table agree with the two R4 reports.

**What I did**
This was a read-only check: I read the diff, both R4 reports, the amended §3 text, and the relevant parts of `maintenance.py`, `maintenance_owner.py` and `movement_store.py`. I also ran the scratchpad prototype on extra sentences; it illustrates the rule and is not the contract.

SIGN-OFF: APPROVED — both R4 findings are resolved and the diff adds no blocking fault or contradiction.
