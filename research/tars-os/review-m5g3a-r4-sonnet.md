# M5-G3a implementation review R4 — Sonnet

I found no blocking (P0 to P2) defects at `4b2d1b7`. All round 3 findings from both reviewers are fixed. There are six P3 items.

## Findings

**[P3] Two body follow-up completion checks have no test**
- **Where:** [m5g3_body_check.py:633](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:633) (changed file refused) and :655 (no completion hash gives `incomplete`).
- **Failure scenario:** a later change drops either check. A follow-up edited after completion, or one that never recorded completion, could then be scored as `pass` with the suite still green.
- **Evidence:** I replaced both conditions with `if False:` and the whole of `test_m5g3_live_scripts.py` passed. `test_a_supplied_follow_up_that_is_incomplete_is_never_scored_as_a_pass` truncates the file, so the unfinished-file check catches it first. The top-up versions of both checks are tested.
- The code itself is correct.

**[P3] The temporary-file-and-rename writer has no test of its own**
- **Where:** [m5g3_harness.py:1284](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1284).
- **Failure scenario:** `write_atomic` regresses to a plain `write_text`, and an interruption leaves a torn record that blocks resume.
- **Evidence:** that mutation survived the interruption, record, resume and follow-up tests I selected. Those tests replace `write_atomic` itself, so they never exercise its inside.

**[P3] `label-export` accepts an unfinished main run**
- **Where:** [m5g3_tone_acceptance.py:1239](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1239), compared with the gate at :1127.
- **Failure scenario:** the main run is interrupted in the reserve, with fewer than 15 web runs. The operator exports and gets labels. `run --set topup` then refuses. Resuming the main run changes its hash, so the map no longer matches and the labelling must be redone. No run is lost.
- **Evidence:** from reading the code.

**[P3] The "earlier export was interrupted, delete it" message appears for any non-empty folder**
- **Where:** [m5g3_harness.py:1269](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1269).
- **Failure scenario:** `--out-dir` names a completed earlier sheet folder, or the run folder, with a new `--map-out`. The tool says to delete that folder, which may hold labellers' marks or results.
- **Fix:** say the folder is not empty, and suggest a new folder before deletion.
- **Evidence:** from reading the code.

**[P3] An auxiliary output outside the main results' folder cannot be flattened into one folder**
- **Where:** [m5g3_harness.py:1262](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1262).
- **Failure scenario:** the top-up or follow-up was written to a sibling folder, so the record holds `../x/topup.jsonl`. All files are then copied into one folder, and `score` refuses. Recreating the layout recovers it.
- **Suggestion:** tell the operator to keep `--out` beside the first results file.

**[P3] `open_results` overwrites any existing file that has no newline**
- **Where:** [m5g3_harness.py:363](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:363).
- **Failure scenario:** a mistyped `--out` points at an unrelated one-line file, which is replaced by a manifest instead of being refused. The fix brief asked for this only on a torn first line.
- **Evidence:** from reading the code.

## Round 3 findings

| Finding (reviewer) | Status | Test fails without the fix |
|---|---|---|
| Disputed replies lower precision (Sonnet P1, Sol P2) | Fixed | Yes |
| Second top-up or follow-up under the same name in another folder (Sonnet P2, Sol P1) | Fixed | Yes |
| Stale marks score a new run (Sol P1) | Fixed, ids bound to the results hash | Yes |
| Follow-up ignored when stage-one marks show no failure (Sonnet P2) | Fixed | Yes |
| Incomplete supplied follow-up ignored (Sol P2) | Fixed | Yes for the recorded-question check. The completion-hash backstop is untested (first P3) |
| Web coverage test proved nothing (Sonnet P2) | Fixed | Yes |
| Interrupted record or first manifest write blocks resume (Sol P2, Sonnet P3) | Fixed | Yes for the torn first line. The atomic writer is untested inside (second P3) |
| Turn-task exception scored as an answer (Sol P2) | Fixed | Yes |
| Last reply names every model bucket (Sol P2) | Fixed | Yes |
| Interrupted reserve run loses the top-up (Sonnet P3) | Fixed, apart from the export case (third P3) | Yes |
| `_check_topup_record` and memory minimum untested (Sonnet P3) | Fixed | Yes, and the conversation and web minimums too |

On operator sequences: I found no good run that is refused or lost in normal use. That covers the normal sequence, resume at each step, and scoring after files are copied together in one layout. I also found no failing, incomplete, mixed or stale input that reaches `pass` without deliberate tampering. The core absorbs its own turn-task cancellations inside `_run_turn`, so a THINK timeout or speaking watchdog is still recorded as a provider failure, not a local fault.

## What I ran
All offline, in my own copies of `4b2d1b7`:
- `tests/test_m5g3_live_scripts.py` and `tests/test_voice_movement_core.py`: all passed.
- 26 mutations of the fixes. The first batch hit the 30-minute background limit after 21, so I ran the other five from a fresh copy.
    - Survivors: the two body completion checks (confirmed against the whole test file) and the atomic writer.
    - A third survivor, the "follow-up supplied but no failing question" check, is redundant with the recorded-question check.
- I read the three scripts, the diff and the relevant parts of `core.py`.

`wt-plan` showed clean in `git status` afterwards.

## Not verified
- The full suite, mypy and ruff.
- Any live provider, network call, Pi run or real clause timing.
- A real process kill, and an actual copy to another machine.
- The other tests in `test_voice_movement_core.py` for the same race pattern (fix brief item 9).
- The implementer's table of values read from files; I did not have it and checked the code directly.

SIGN-OFF: APPROVED
