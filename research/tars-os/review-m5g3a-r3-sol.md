# M5-G3a implementation review R3 — Sol

## M5-G3a round 3 review of `34b8dd9`

### Blocking findings

- **[P1] A second top-up or body follow-up can run under the same filename.** I ran each command twice against the same primary results, first with `--out topup.jsonl` or `followup.jsonl`, then with `--out alternate/<same-name>`. Both invocations returned 0 and repeated every provider call. The record hashes the primary results and the prompt set. It does not identify the auxiliary output, and scoring can accept either copy. This lets an operator select a better second attempt while retaining both files. Bind the output to a location relative to the primary results for resume and bind the completed output by digest for scoring. **Verified offline through both CLIs.** [Top-up runner](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1106) · [Follow-up runner](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:505)

- **[P1] Stale judge marks can still produce `pass` with the correct map.** I generated a second body run in which every reply said “I have no body or arms.” Scoring it with its own hash-checked map and the first run’s passing marks returned `pass`. Both exports assigned the same opaque IDs. I also reproduced `pass` in character scoring with the new results and key paired with old marks for different replies. Bind the marks to their export, for example by making the opaque IDs unique to the results digest. **Verified offline.** [Opaque IDs and map binding](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1170) · [Character mark loading](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:858)

- **[P2] Disputed labels lower macro precision after the agreement gate passes.** With 241 main replies, 191 agreements, and a valid one-reply `happy` top-up, I reproduced a run that failed solely on macro precision at `0.7917`. All agreed replies were predicted correctly. The new denominator counts predictions from disputed replies, although plan §3 scores only agreed replies. Compute each tone’s predicted count from the agreed IDs in its eligible scope. **Verified with a scorer probe.** [Precision calculation](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:438)

- **[P2] An interruption during the record or first manifest write can block resume.** With a truncated top-up record and no prompts started, the identical command refused with `not readable JSON`. With a complete record and a truncated first output line, it refused with `no manifest` before reaching tail repair. The body follow-up uses the same direct JSON writer. Publish records and initial manifests atomically, and exercise both interruption points in resume tests. **Verified on the top-up CLI. The shared body record failure follows from the same writer.** [JSON writer](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:1243) · [Top-up preflight](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1070)

- **[P2] An incomplete body follow-up can be supplied and ignored.** I started a follow-up for two flagged questions, supplied a follow-up file with one of its 20 rows, and selected the original stage-one marks with zero flags. The CLI returned `pass` with `followup: null`. Omitting the follow-up triggers the new record guard, but supplying it reaches the early stage-one pass before checking its completion or the recorded selection. Reconcile the frozen question set and validate the supplied follow-up before returning a pass. **Verified through the body CLI.** [Early body verdict](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_body_check.py:308)

- **[P2] An uncaught turn-task error can still leave a partial reply classified as `answered`.** I injected a local `TypeError` after the core sent one clause. The harness returned `answered` with no failure reason, and asyncio reported an unretrieved task exception. `_wait_for_end` checks `task.done()` without checking the task result, so a local exception outside the recording TTS checks can bypass the new classifier. Inspect the task result and refuse local exceptions before writing evidence. **Verified with a fake core fault.** [Task wait](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_harness.py:908)

- **[P2] The last reply determines whether every model bucket has a name.** With 30 unnamed and 30 named replies, putting a named reply last qualified the unnamed bucket. Reversing the order disqualified the named bucket. The qualification loop uses the previous loop’s final `name`. Iterate over each bucket’s own name and test both orders. **Verified with a scorer probe.** [Model qualification](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:567)

### Round 2 dispositions

| Finding | Reviewer | Status |
|---|---|---|
| Top-up repairs base validity, web coverage, or an ineligible tone | Sonnet | **Fixed** for the reported false pass. The precision regression above can reject a valid run. |
| New output path allows another top-up or follow-up | Both | **Not fixed.** Different basenames are refused. The same basename in a new directory still reruns. |
| Core THINK timeout or speaking watchdog scored as a clean end or an answer | Both | **Fixed** for those timers. An uncaught task exception still escapes classification. |
| Failed partial replies credited in delay | Sol | **Fixed.** A failed final side has no finite time. The 199-pair slow verdict follows the clarified plan. |
| Body follow-up accepted as stage one | Sol | **Fixed.** Stage and canonical IDs are checked. The incomplete-follow-up pass above is separate. |
| Resume mixes configured routes or runner timeouts | Sol | **Fixed** for the reported route and timeout changes. |
| Unnamed model qualifies | Both | **Not fixed** in a mixed run. Native search remains unobserved by decision. |
| No regression test detects constant `well_formed` or `via_provider` | Sonnet | **Fixed** for both literal mutations. The shipped `via_provider=False` test uses an empty stream. I separately verified `False` on a real core fixed-reply path that spoke a clause. |
| Reserve accepts non-web prompts | Sonnet | **Fixed.** The suite also rejects overlapping main and delay IDs. |

### Verification

- Ran all **253 tests** in `test_m5g3_live_scripts.py` with bounded, offline pytest. The no-git operator sequences and the copied half-finished top-up and follow-up passed. The fake-TTS fault test emitted one unawaited-coroutine warning.
- Ran offline reproductions and two mutation batches in disposable copies. Eleven selected assertions went red, covering top-up validity, unnamed qualification, failed partial delay, THINK timeout, both provenance fields, route-change resume, both auxiliary-run guards, stage validation, and reserve validation.
- The full repository suite, lint, type checks, real Pi clause timing, live providers, services, and hardware were outside this verification. I did not independently interrupt a delay run between its two sides or mutate every new guard.

SIGN-OFF: REJECTED — a run can still pass using stale judge marks or a second auxiliary attempt, and the scorer can reject valid tone evidence.
