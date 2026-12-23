# M5-G3a implementation review R5 — Sonnet

I reviewed `a22f1e1` and found no blocking defects (P0 to P2). All round 4 findings from both reviewers are fixed. There are two P3 items.

## Findings

**[P3] The refusal for an incomplete main run at tone export has no test**
- **Where:** [m5g3_tone_acceptance.py:1298](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1298)
- **Failure scenario:** a later change drops the `main_gaps` check. A main run with unfinished main prompts, but web coverage already reached, could then be exported and labelled. Resuming it changes the file's hash, so the map stops matching and the labelling has to be redone.
- **Evidence:** I replaced `if main_gaps:` with `if False:`, and the whole of `test_m5g3_live_scripts.py` still passed. The reserve half of the same gate and the top-up and body export checks are tested. The code itself is correct.

**[P3] Scoring an unfinished delay run says all pairs are finished**
- **Where:** [m5g3_tone_acceptance.py:1129](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1129), reached from line 1404.
- **Failure scenario:** `pairs` is interrupted at, say, 100 of 240 pairs, and the operator runs `score --kind delay`. There is no analysis file, so the message says "the pairs are all finished, so no provider call is made". Running `pairs` again will in fact call the provider for the remaining pairs. Nothing is lost and the resume is correct, but the message is wrong.
- **Fix:** drop the parenthesis, or add it only when `delay_file_gaps` reports nothing.
- **Evidence:** from reading the code. `_stored_analysis` runs before any completeness check.

## Round 4 findings

| Finding (reviewer) | Status | Test fails without the fix |
|---|---|---|
| Symlink output replaced after success (Sol P2) | Fixed | Yes |
| Resume calls the provider on a completed top-up or follow-up (Sol P2) | Fixed, checked before the output is opened | Yes, both |
| Delay scores without a recorded analysis (Sol P2) | Fixed. Pairs hash, prompt hash and recompute are checked, and the character export and score need it too | Yes, each check |
| Three stale-marks tests pass without the results digest (Sol P3) | Fixed | Yes, all five fail |
| Export message advises deleting a folder (both, P3) | Fixed | By its assertions on the new message |
| Export of an unfinished run (Sonnet P3) | Fixed | Yes, except the incomplete-main branch (first P3) |
| Two body completion checks untested (Sonnet P3) | Fixed | Yes |
| `write_atomic` untested inside (Sonnet P3) | Fixed | Yes |
| Auxiliary output outside the main folder (Sonnet P3) | Fixed for top-up and follow-up | Yes, both |
| `open_results` overwrites an unrelated file (Sonnet P3) | Fixed | Yes |

## Operator sequence, resume and flat folder
I found no good run that the fixes now refuse or lose.
- **Normal sequence:** `pairs` still writes the analysis itself, so there is no extra manual step.
- **Resume:** a top-up or follow-up without a completion hash still resumes. A completed one exits 0 and runs nothing.
- **Flat folder:** the new same-folder rule keeps records valid after copying. The analysis is found by the pairs file's name.
- **Scoring on another machine:** the delay recompute uses a fixed-seed bootstrap and no float summation, so I see no reason for it to differ. I did not run it on a second machine.

## What I ran
All offline, in my own copy of `a22f1e1`:
- The whole of `tests/test_m5g3_live_scripts.py`, which passed.
- 18 mutations of the fixes; 17 were caught, and the survivor is the first P3.
- A separate mutation removing the results digest from the blind IDs, which failed all five stale-marks tests.

`wt-plan` is still at `a22f1e1` with a clean `git status`.

## Not verified
- The full suite, mypy and ruff.
- Any live provider, network call or Pi run.
- A real process kill, or an actual copy to another machine.

SIGN-OFF: APPROVED
