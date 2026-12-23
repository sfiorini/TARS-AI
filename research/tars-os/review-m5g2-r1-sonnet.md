# M5-G2 implementation review R1 — Reviewer 1 (Sonnet)

# M5-G2 implementation review, round 1 (Reviewer 1), commit `54e5acc`

Probes and mutations ran on a temporary copy of the checkout, with simulation only. The repo was not edited.

## Findings

**[P0] One `talk_*` approval makes the whole approval store invalid**
- **File:** `src/tarsos/movement_store.py:1938-1940` (writer), `:1983-2017` (`_approval_root`), `:2092-2104` (status check).
- **Claim:** `_approve_locked` adds `family` and `direction_observed` to the record. The versioned schema rejects both fields.
- **Analysis:** the first `talk_*` approval is written, because only the old contents are validated before the write. After that every read of the store fails.
  - All catalog and user approvals become invalid.
  - No further `approve` works, and `revoke` fails for both talk and catalog moves.
  - `talk_*` can never be dispatched.
  - All eight talk names get the extra fields, sway included.
- **Evidence:** I stubbed only the qualification-evidence lookup.
  - Approve `right_hi`, then `talk_shrug`.
  - `right_hi` status becomes `approval store invalid: approval record fields do not match the versioned schema`.
  - `approve bow`, `revoke right_hi`, `revoke talk_shrug` and `list_approvals` all raise the same error.
  - No test completes a talk approval; `tests/test_expressive_policy.py` stops at the flag or at missing evidence.
- **Recommendation:**
  - Accept the two fields, for `talk_*` records only, in both `_approval_root` and `_approval_status_locked`.
  - Require `direction_observed is True` on read for `shoulders` and `one_arm`. The plan says stored and required, and nothing checks it on read.
  - Add an approve, dispatch and revoke round-trip test that also asserts a catalog approval is unaffected.
- **Confidence:** high.

**[P1] The validator accepts `one_arm` sequences that break the arm order and the beat limit**
- **File:** `src/tarsos/talk_validator.py:187-249` (`_check_transition`, `_authored_beats`).
- **Claim:** the plan's order is main, forearm, hand, then beats of one joint, then stow in reverse, with at most 2 beats. Only "one arm joint per phase" and the support order are enforced.
- **Analysis:** an authoring or data change that moves the arm in an unsafe order loads, arms and can be approved. Prefix recovery assumes the plan order.
- **Evidence:** with exact 80/80 support, all of these were accepted:
  - forearm raised before main;
  - hand moved with main and forearm stowed;
  - main stowed while the forearm is still out;
  - forearm cycling 45, 30, 20, 30, 20, 30, 20: three out-and-backs counted as zero, because only returns to the first raised value count.
- **Recommendation:**
  - Enforce the raise order and the reverse stow order.
  - Allow beats on one joint only.
  - Count reversals of direction, not returns to the first raised value.
  - Add one refusal test for each.
- **Confidence:** high.

**[P1] The first two prefix stops of `talk_greet` and `talk_goodbye` are refused**
- **File:** `src/tarsos/talk_validator.py:264`, reached from `maintenance_owner.py:917`.
- **Claim:** section 2 requires every prefix stop of all eight to pass.
- **Analysis:** a stop before any arm joint moves has no arm side, so `_side_of` raises "a one_arm sequence moves no arm". These are the height-only and height-plus-swing stops, the most cautious supported rehearsals for P5.
- **Evidence:**
  - I ran every stop of all eight through `compile_movement_sequence` and `validate_prepared_talk`. `row_000_legs` and `row_001_legs` of both sequences are refused, and all other stops pass.
  - `tests/test_talk_validator.py:338` skips exactly this case with `continue`, on synthetic sequences.
- **Recommendation:** take the side from the full declared sequence, or from the supported leg that moves. Test every stop of the eight shipped sequences.
- **Confidence:** high.

**[P2] Talk display names entered the voice phrase namespace**
- **File:** `src/tarsos/movement_store.py:1180-1181`, `:1197-1198`, `:1277-1278`, and `match_voice_command`'s `_contains_multiple_movement_names(utterance, movements)`.
- **Claim:** section 2 says `talk_*` entries are excluded from voice phrase generation and matching. Only the final matching loop excludes them.
- **Evidence:**
  - `associate right_hi --alias greet` (also `happy`, `goodbye`, `shrug`) is now refused as a "collision with a generated movement form".
  - "right hi happy" now counts as two movement names.
- **Analysis:** an existing operator registry with such an alias would be rejected as a whole, which stops catalog voice moves.
- **Recommendation:** filter the expressive source out of `known`, `generated` and the multiple-name check.
- **Confidence:** high.

**[P2] No test fails if the owner stops running the family validator**
- **File:** `src/tarsos/maintenance_owner.py:914-921`.
- **Evidence:** I replaced the `validate_prepared_talk` call with a no-op. The validator, policy, caps, parity and prefix-recovery test files all still passed.
- **Recommendation:** add an owner test where a live dial, for example amplitude on `talk_greet`, makes `_arm` refuse.
- **Confidence:** high.

**[P2] Ordinary phrases select `talk_goodbye`, an arm-moving gesture**
- **File:** `src/tarsos/emotion.py:113-116`, `:226`.
- **Evidence:** all four return `talk_goodbye`:
  - "I will take care of that."
  - "That took so long."
  - "I can see you are busy."
  - "Here is how to say goodbye in French."
- **Analysis:** farewell phrases match anywhere in the clause. This is separate from the known recall work, and nothing moves until G3.
- **Recommendation:** require farewells to close or open the clause, and drop or constrain `take care`, `so long` and `see you`.
- **Confidence:** high.

**[P3] An existing user movement named `talk_*` breaks all movement listing**
- **File:** `src/tarsos/movement_store.py:893`.
- **Analysis:** `list_movements` raises instead of refusing only that file, so catalog listing and voice stop too. This comes from reading the code; I did not run it.
- **Recommendation:** skip that file and report it.
- **Confidence:** medium.

## Checked without findings
- **Speed caps and write interval:**
  - Removing the `v_max` cap, the owner's caps, or both interval mechanisms makes tests fail.
  - Removing only the `_step` gate survives, which is acceptable because the scheduling already covers it.
  - By code reading, uncapped arms take the old path, and watchdog, lease and sensor timing are unchanged.
- **Owner policy:** removing the policy check or the voice skip makes tests fail.
- **Abort:** during the action phases it stops with arms off and legs held, the recorded limitation. During recovery it finishes the recovery.
- **Test run:** the eight G2 test files I ran passed.

## Disclosed deviations
All three are acceptable:
- **Beat holds removed:** the 24 s rule is kept.
- **3× recovery-deadline factor:** it covers the 60 ms frame gap.
- **82 calibration rows:** the 66 catalog rows keep their pinned hash. I did not recompute that hash.

SIGN-OFF: REJECTED — one `talk_*` approval invalidates the whole approval store, the validator accepts out-of-order arm motion and extra beats, and four required prefix stops are refused.
