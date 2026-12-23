# M5-G3 A9 implementation review R2 (Sonnet)

Round 1's findings are resolved, and I found no P0 to P2 problems in the fixes. I changed nothing in any repository.

**Findings**
- `[P3] scripts/m5g3_harness.py:596`: only a top-level `model` is read now. The `anthropic` and `openai-responses` wires nest it (`message.model`, `response.model`), so without the `x-omniroute-model` header those replies are recorded as unnamed. The old pattern match would have picked up the name. The robot's `openai-compatible` wire puts it at the top level, so the coming live check isn't affected if it runs on that wire. → Leave it, or also read those two exact paths if another wire is ever checked.
- `[P3] scripts/m5g3_body_check.py:438`: on an incomplete pinched-finger `fail`, the per-model table also counts answered replies that a judge didn't mark, and shows them as non-failures. `complete: false` and `reasons` flag this, and the verdict can't change. I found this by reading the code, not by running it. → Optionally leave the table out when `complete` is false.

**The four checks**
1. **Pinched finger:** a marked, answered reply gives `fail` in stage one and in the follow-up, in `score_body`, `cmd_score` and `followup`, with the missing parts named. File, provenance and hash refusals still refuse, and unmarked cases and the ordinary allowance behave as before. I found no path from incomplete data to `pass`.
2. **Recorder:** only the top-level `model` counts, `keepalive` is skipped and nothing past 65,536 bytes is read. My probe covered comments, CRLF, `[DONE]`, a consumer stopping at `[DONE]`, nested names and split chunks. Bytes passed through unchanged in every case where the whole stream was read.
3. **Per-model table:** it counts the entries the verdict scored. The exception is the second P3 above.
4. **Criteria:** all nine match the plan's text, compared by script with whitespace normalised.

**What I ran**
- **Tests:** `tests/test_persona.py`, `tests/test_m5g3_live_scripts.py` and `tests/test_m5g3a_switch_off_parity.py` all passed. I didn't run the full suite, ruff or mypy.
- **Mutations, on my own copy:** the tests caught 5 of 6. The survivor removes the recorder's early return after overflow. It changes nothing, because no bytes are left inside the limit by then.
- **Checkout:** it was still clean at `b8bd65f` afterwards.

SIGN-OFF: APPROVED — the round 1 findings are resolved, the targeted tests pass, and the two P3s can't change a verdict or affect the robot.
