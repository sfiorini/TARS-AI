# M5-G3a implementation review R3 — Sonnet

Reviewer 1 of 2, M5-G3a round 3, commit `34b8dd9`.

Most round 2 findings are fixed. One fix broke precision scoring and now refuses good runs. A second top-up or follow-up can still be run and can turn `fail` into `pass`.

## Findings

**[P1] Replies the labellers disagreed on now count against precision, so a good run can fail**
- **Where:** [m5g3_tone_acceptance.py:461-463](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:461).
- **Cause:** `keys` is now every answered reply (`base_keys` or `all_keys`), and `predicted_as` filters only on the predicted label. At `131f421` it was built from `scored = list(agreed)`. A disagreed reply can never be a hit, but it sits in the precision denominator.
- **Plan:** "only agreed replies are scored".
- **Scenario:** the model tags every reply correctly, and one labeller differs on 22 % of replies. Agreement is above the 0.75 line, but the run fails.
- **Evidence:** same data on both commits.

| Agreement | Macro precision at `34b8dd9` | Verdict at `34b8dd9` | Verdict at `131f421` (precision 1.0) |
|---|---|---|---|
| 0.90 | 0.900 | pass | pass |
| 0.819 | 0.822 | pass | pass |
| 0.781 | 0.783 | **fail** (`macro_precision`) | pass |
| 0.762 | 0.767 | **fail** | pass |

- **Why tests miss it:** `test_precision_counts_false_positives_from_every_reply` (line 1534) has both labellers agreeing on everything.
- **Fix:** `predicted_as = [k for k in keys if k in agreed_scope and predicted[k] == emotion]`. Add a test with disagreements.

**[P2] A second top-up or follow-up is accepted when it uses the same file name in another folder**
- **Where:** [m5g3_tone_acceptance.py:1108](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1108), [m5g3_body_check.py:507](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:507), `same_record` at `m5g3_harness.py:1219`.
- **Cause:** `same_record` ignores `out_path`. The record then matches a new, empty output with the same name, and the run treats it as a resume.
- **Scenario:** `--out try1/topup.jsonl` gives a bad result. `--out try2/topup.jsonl` runs every prompt again, and only that file is scored. No file is deleted or edited.
- **Reproduced through the CLI:**
  - Top-up: the first scored `fail`, the second ran (rc 0) and scored `pass`.
  - Follow-up: `try1/fu.jsonl` scored `fail`, `try2/fu.jsonl` scored `pass`.
- **Why tests miss it:** the two "second ... refused by the record" tests change the file name.
- **Fix:** if the record exists and the output is missing or empty, require the resolved path to equal the record's `out_path`. A resume of a half-finished file copied elsewhere still works, because that file exists. The only extra refusal is a record copied without any output.

**[P2] A body follow-up is ignored if the stage-one marks given to `score` show no failure**
- **Where:** [m5g3_body_check.py:314](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:314).
- **Cause:** the failing questions are recomputed from whatever marks are passed. They are never compared with the record's `failing_questions`.
- **Scenario:** the follow-up was run because marks `a2` failed a question. At scoring, the operator passes an earlier or revised marks file without that failure.
- **Evidence:** with every follow-up reply marked as failing, `score` returned `pass`.
- **Fix:** when a record exists, require the recomputed failing questions to equal the recorded ones, otherwise `incomplete`.

**[P2] The web-coverage regression test passes without its fix**
- **Where:** [test_m5g3_live_scripts.py:3324](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3_live_scripts.py:3324), and the Sonnet-data test above it.
- **Cause:** `_perfect_topup` holds no web replies, so it cannot raise web coverage either way.
- **Evidence:** changing line 416 to `web = [e for e in entries if _eligible_web(e)]` leaves the whole file passing. That is Sonnet's round 2 case, where web runs went from 5 to 20.
- **Fix:** give the top-up in that test executed web replies.

**[P3] Smaller points**
- **Interrupted reserve run loses the top-up.** `run --set topup` accepts a main file whose reserve stopped early, with fewer than 15 web runs (`m5g3_tone_acceptance.py:1079`). Resuming the main run afterwards changes its hash. Reproduced: `score` then refuses with "the top-up record names another main results file", and only deleting the record recovers. Refuse the top-up until web coverage is reached or the reserve is used up.
- **Record writes are not atomic.** `write_json` (`m5g3_harness.py:1243`) can leave an empty or torn record if interrupted, and resume and score then refuse. A torn manifest line in a new results file likewise needs a manual delete. From reading the code only.
- **Two more checks have no test.** Both mutations survived:
  - Removing `_check_topup_record` from `score` (line 1251).
  - Counting the memory minimum over main plus reserve (line 418).

## Round 2 findings

| Finding | Status | Test fails without the fix |
|---|---|---|
| Sonnet P1: top-up counts in every gate | Fixed, but broke precision (P1 above) | Valid rate, tones not eligible and agreement: yes. Web: **no** |
| Sonnet P2 / Sol P2: unnamed model qualified | Fixed | Yes |
| Sonnet P2 / Sol P2: provider stall or THINK timeout not a failure | Fixed | Yes |
| Sonnet P2: `well_formed`, `via_provider` untested | Fixed | Yes |
| Sonnet P3: reserve prompts not checked as `web` | Fixed | Yes |
| Sonnet P3: follow-up can be re-rolled | **Not fully fixed** (other folder) | Only for another file name |
| Sol P1: follow-up scored as the whole body check | Fixed | Yes |
| Sol P1: failed partial replies pass the delay check | Fixed (verdict order follows the plan) | Yes |
| Sol P1: resume mixes routes | Fixed | Yes |
| Sol P2: second top-up via a new output path | **Not fully fixed** (same name, other folder) | Only for another file name |
| Sol P2: native web search unobserved | Declined, as decided | n/a |

## What I ran
All offline, in my own copies of the checkout:
- `tests/test_m5g3_live_scripts.py`, run once unmodified, then about 30 mutations of the fixes. The survivors are reported above.
- A precision comparison between `131f421` and `34b8dd9`.
- CLI probes for the second top-up, the second follow-up, the changed marks and the interrupted reserve.

The `wt-plan` checkout and the TARS-OS working tree showed clean in `git status` afterwards.

## Not verified
- The full suite, mypy and ruff.
- Behaviour on the Pi, or with a live provider or real clause times.
- Delay and character resume after a real process kill (read in the code only).
- The other test files.

SIGN-OFF: REJECTED — precision now counts replies the labellers disagreed on, which fails good runs, and a second top-up or follow-up in another folder can still turn a fail into a pass.
