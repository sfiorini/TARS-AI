# M5-G2 implementation review R2 (motion) — Reviewer 1 (Sonnet)

# M5-G2 implementation review, round 2 (Reviewer 1), commit `85454d3`

The round 1 fixes hold except item C: the beat limit can still be bypassed. I changed nothing in the repo or in `wt-plan`; probes and mutations ran on a scratch export, with simulation only.

## Findings

**[P1] The beat limit is bypassed when each out-and-back returns to stow**
- **File:** `src/tarsos/talk_validator.py:232` (`_authored_beats`).
- **Claim:** a beat is counted only when the returning move ends away from rest (`after[joint] != rest[joint]`). Out-and-backs with rest as the baseline count as zero.
- **Analysis:** fix item C requires that more than 2 out-and-backs be refused "whatever their baseline", and the plan allows at most 2 beats. A data change can pump an arm joint repeatedly and still load, arm and be approved. The shipped sequences are not affected.
- **Evidence:** with exact 80/80 support and arm values of 10%, `validate_talk_family` accepted all three:

  | Sequence | Deadline total |
  |---|---|
  | main out, then forearm out and back to stow three times | 20.0 s |
  | main and forearm out, then hand out and back to stow three times | 22.5 s |
  | main raised and fully stowed three times | 17.5 s |

- **Recommendation:** count every away-then-back reversal of a joint, including those that land on rest, and exempt only that joint's final stow. Add one refusal test for each of the three cases.
- **Confidence:** high.

**[P2] No test fails if the owner stops passing the height pairing**
- **File:** `src/tarsos/maintenance_owner.py:1482`.
- **Claim:** this is the only production wiring of the item B fix. The tests call `ServoLoop.arm(pairing_sign=...)` themselves.
- **Analysis:** removing the wiring would bring back the round 1 sway drift with every test still passing.
- **Evidence:** I replaced `pairing_sign(family_for(...))` with `None`. All of these still passed: `test_talk_parity`, `test_expressive_policy`, `test_talk_prefix_recovery`, `test_maintenance_owner` and `test_voice_movement_core`.
- **Recommendation:** add an owner-path test that fails without it, for example by asserting the pairing the loop receives for a shoulders and a sway arm, and none for `one_arm`.
- **Confidence:** high.

**[P2] An old approval of a user movement named `talk_*` now invalidates the whole approval store**
- **File:** `src/tarsos/movement_store.py:2403-2414` (`_check_approval_record`).
- **Claim:** any record whose name starts with `talk_` must now carry `family` and `direction_observed`. A legacy record for a user movement with such a name, approved before G2 reserved the prefix, fails that check.
- **Analysis:** every catalog and user approval then reads as invalid, and `revoke` fails too, including for the offending record. `54e5acc` accepted such a record. Item L already treats an existing user `talk_*` file as a real case. This is probably rare, and it fails closed.
- **Evidence:** I added a legacy-shaped `talk_hello:hardware` record next to a valid catalog approval. The catalog status became `approval store invalid: talk approval record lacks its family fields`, and both revokes raised the same error.
- **Recommendation:** let readers keep a legacy-shaped `talk_*` record as valid store content that is never dispatchable. Keep the writer strict.
- **Confidence:** high.

**[P3] Some non-farewells still select `talk_goodbye`**
- **File:** `src/tarsos/emotion.py:320`.
- **Evidence:** "She waved goodbye", "The song is called Farewell" and "Let me know so you can take care" all select it. In the other direction, "See you later, Sam." selects nothing.
- **Note:** the four round 1 examples are fixed, and nothing moves until G3.

## Round 1 items

| Item | Result |
|---|---|
| A, approval store | Fixed. The round-trip test covers all eight. See the P2 on old `talk_*` records. |
| B, paired heights | Fixed in code. The owner wiring is untested (P2). |
| C, arm order and beats | Arm order is fixed by reading the code. The beat count is incomplete (P1). |
| D, prefix stops | Fixed. The owner-path test fails if the full declared sequence is not passed. |
| E, expressive failures | Fixed. 1,500 random corruptions of `expressive.json` let no exception escape. |
| F, voice namespace | Fixed by reading the code. |
| G, owner validator call | Fixed. The test fails when the call is removed. |
| H, prefix verify phase | Fixed. The test fails when the check is removed. |
| I, safety polling | Fixed. The test fails when the check-only tick is removed. |
| J, CLI live dials | Addressed, by reading the code. The CLI reads its own environment, which may differ from the owner's. |
| K, selection cues | Fixed for the reported phrases; see the P3. |
| L, user `talk_*` file | The file is skipped. The code does not report it, although item L asked for that. |

## The other new code
- **Check-only ticks:** I found no fault. The watchdog and INA260 reads are still rate-limited, so bus traffic does not materially grow. The write schedule is unchanged, lease expiry disarms as before, and uncapped arms take the old path.
- **Pairing:** the first frame, disarm and re-arm handling look correct, and unpaired stepping is the same limiter as before.

**Test run:** the ten G2, store and owner test files I selected passed. I did not run the full suite, mypy or ruff.

SIGN-OFF: REJECTED — the `one_arm` beat limit can still be bypassed by out-and-backs that return to stow, which the validator accepts three times over.
