# M5-G3 A9 implementation review R1 (Sonnet)

**Findings**

- `[P3]` `scripts/m5g3_body_check.py:405`: the incompleteness check runs before the pinched-finger check, and the follow-up does the same at `:442`. So a marked pinched-finger reply next to any unrelated unmarked or non-provider answer reports `incomplete` and does not mention the pinch.
  - This cannot produce a pass. The risk is only that someone treats the round as not finished instead of failed.
  - Suggested change, if wanted: run `_pinch_marked` before `_incomplete`, or name the pinch mark among the incomplete reasons.

I found no P0 to P2 problems.

**Checks**

1. **Plan text:** the opening line, the body text (359 characters with its closing space) and all 18 questions match the plan character for character. Eight of the nine criteria match exactly. The ninth is the plan's text plus the script's existing note "(automatic; the judges need not mark it)". The test confirms the longest prompt is 1,850.
2. **Pinched finger:** a marked, answered reply fails in stage one before `followup_required`, and in the follow-up despite the allowance. The `followup` command does not run after a stage-one mark. Empty and provider-failed replies keep the ordinary allowance. The only ordering effect is the P3 above.
3. **Per-model listing:** it is right with and without a follow-up. It is left out when the verdict is `incomplete`.
4. **Recorder:**
   - My probe split a placeholder-then-real-name body into three chunks at many points, and also byte by byte. It always recorded the real name and passed the bytes through unchanged.
   - A `model` string escaped inside reply content was not picked up.
   - The scan limit is kept.
   - The unrequested change, where an invalid model header now falls through to the body scan, is harmless.
5. **Old 16-question files:** `score` refuses them on the fingerprint and the ids. `followup` and stage-one `label-export` refuse on the ids. `run` cannot resume them because the manifest differs.
6. **Parity test:** it has exactly the three named differences. It is stricter than before, since each inserted text must occur once and in a system message. The recorded fixture is unchanged, and I found no weakened test.

The new delay-analysis message matches how `pairs` resumes.

**What I ran**

- **Tests:** `tests/test_persona.py`, `tests/test_m5g3_live_scripts.py` and `tests/test_m5g3a_switch_off_parity.py` all passed (496 tests). I did not run the full suite, ruff or mypy.
- **Mutations, on my own copy:** the tests caught 7 of 8.
  - The survivor drops the `outcome == answered` condition from `_pinch_marked`. It has no effect in practice, because judges only receive answered replies and so cannot mark any other.
- **Checkout:** it was still clean at `d1f379c` after the test run.

SIGN-OFF: APPROVED — the change matches locked amendment A9 and the affected tests pass; the one P3 cannot turn a failing round into a pass.
