# M5-G3a implementation review R4 — Sol

## M5-G3a round 4 review of `4b2d1b7`

### Findings

- **[P2] An auxiliary run can finish successfully and then be refused because its output was a symlink.** I pointed `current.jsonl` at a new `intended.jsonl` and ran a top-up. The command returned 0. The record named `intended.jsonl`, but the atomic manifest write replaced the symlink and put the replies in `current.jsonl`. Both resume and score then refused the original path. The body follow-up uses the same path resolution and writer. Resolve the destination once and use it for both the record and the write, or refuse symlink outputs before creating the record. Verified offline for top-up. [Relative path binding](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1262) · [Atomic replacement](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1294)

- **[P2] Resume can make new provider calls against a completed auxiliary record before checking its hash.** I copied a valid completed top-up record alongside an older three-row copy of its six-row output. Resume made three provider calls and appended three new replies, then refused with `hash differs`. This can happen when an operator restores results and records from different snapshots. Check the completion hash before opening the output for writing. If it matches, return without running prompts. If it differs or the output is missing, refuse before making any calls. Verified offline for top-up. Follow-up has the same check-after-run ordering. [Top-up resume](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1159) · [Follow-up resume](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:550)

- **[P2] Delay scoring can pass without a recorded analysis.** A stop after writing the last pair and before publishing the analysis leaves all 240 pairs on disk. I scored that file shape twice. Both calls returned `pass`, neither produced an analysis, and each recomputed the interval. The new hash check only runs when the sidecar exists. Require the committed analysis, verify its pairs digest and prompt provenance, and report the stored verdict. The existing `pairs` resume path can publish the missing analysis. Verified offline with synthetic clause times. [Delay scoring](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1341)

- **[P3] Three stale-marks tests still pass with the results digest removed from the blind IDs.** The top-up test supplies the foreign map along with the marks, so the map check rejects first. Character and body follow-up use different seeds, which already make the IDs differ. I kept the local map and matched the seeds in scratch copies. All five tests then passed on `4b2d1b7` and failed with the digest removed. [Stale-marks tests](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3_live_scripts.py:4739)

- **[P3] The export refusal can tell the operator to delete a directory containing good files.** Any nonempty `--out-dir` with an absent requested map or key is described as an interrupted export. That also happens if the operator points the export at an existing run directory by mistake. Name the nonempty directory and direct the operator to a fresh one. Verified by inspection. [Export directory guard](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1269)

### Round 3 dispositions

| Round 3 finding | Status at `4b2d1b7` |
|---|---|
| Sol · Stale judge marks | **Fixed in code.** The shipped digest regression check is still missing for three of five export kinds. |
| Both · Second auxiliary attempt via the same basename | **Fixed for the reported case.** Top-up regression and a scratch follow-up regression both failed when I restored basename matching. The shipped follow-up test still changes the basename. |
| Both · Disagreements lower precision | **Fixed.** Restoring the old denominator made the disagreement tests fail. |
| Both · Interrupted record or manifest writes | **Fixed for the reported interruptions.** Record and manifest interruption tests passed. I did not mutate every atomic-write guard. |
| Both · Supplied follow-up ignored with different stage-one marks | **Fixed.** The changed-marks test failed with both reconciliation guards removed. The incomplete-follow-up test passed on the reviewed commit. |
| Sol · Turn-task exception becomes an answer | **Fixed.** Removing the task-result check made the exception test fail. |
| Sol · Last reply controls model qualification | **Fixed.** Both orderings failed with the old bucket loop. |
| Sonnet · Web coverage, top-up record check, and composition regressions | **Fixed.** The tests went red when I restored the faulty counters and removed the record check. |
| Sonnet · Top-up can freeze an unfinished reserve run | **Fixed.** Removing the reserve preflight made the regression test fail. |

### Verification

Ran 55 focused offline tests successfully, including the three operator walks, interrupted and relocated resumes, stub refusal, the fake-TTS fault, and all four cases of the voice-movement test. In scratch copies I reproduced the three P2 findings and copied a complete artifact tree to a second directory, then exercised labelling and scoring there. The broader bounded test command reached 71% before its wall-clock cap. Both repositories and the review checkout were read-only throughout.

I did not verify the full suite, lint, type checks, live providers, real clause timing, Pi behavior, hardware, or recovery after an actual process kill.

SIGN-OFF: REJECTED — auxiliary output can become unscorable or trigger new provider calls after completion, and delay scoring can pass without its recorded analysis.
