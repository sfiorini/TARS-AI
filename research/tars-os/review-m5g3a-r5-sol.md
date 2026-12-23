# M5-G3a implementation review R5 — Sol

## M5-G3a round 5 review of `a22f1e1`

No blocking findings. The three offline operator walks completed, and scoring from a single flat folder reproduced all four verdicts. I preserved the results and sidecar filenames and gave the duplicate map filenames distinct names in the flat copy.

- **[P3] The missing-analysis message promises zero provider calls for a partial run.** I removed the final result row and scored the file without an analysis. The command correctly refused, but said “the pairs are all finished, so no provider call is made.” Following its instruction to rerun `pairs` requested exactly one missing prompt side from the fake runner. Make the zero-call claim conditional on all pair sides being recorded. Verified offline. [m5g3_tone_acceptance.py:1127](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/scripts/m5g3_tone_acceptance.py:1127)

### Round 4 dispositions

| Finding | Status and regression evidence |
|---|---|
| Sol · Symlink output can strand a run | **Fixed.** Removing the shared check made the six symlink tests fail. |
| Sol · Completed auxiliary resume can call the provider | **Fixed.** Removing the early return made the matching, partial and missing output tests fail for both commands. |
| Sol · Delay score can pass without stored analysis | **Fixed.** Removing stored-analysis enforcement broke the delay and character tests. A finished pairs file regenerated its missing analysis without a provider call. |
| Both · Nonempty export folder message advises deletion | **Fixed.** Reintroducing deletion advice made the message test fail. |
| Sonnet · Export accepts unfinished results | **Fixed.** Removing the export guards broke the reserve, top-up and body tests. |
| Sonnet · One-line unrelated file is overwritten | **Fixed.** Removing the prefix check made the refusal test fail. |
| Sonnet · Auxiliary output cannot be flattened | **Fixed.** Removing the same-folder checks broke both path tests. The flat copy scored successfully. |
| Sonnet · Body completion checks lack coverage | **Fixed.** Disabling the checks broke the changed-file and missing-hash tests. |
| Sonnet · Atomic writer lacks direct coverage | **Fixed.** Replacing it with a direct write broke all three interruption tests. |
| Sol · Stale-marks tests miss the results digest | **Fixed.** Removing the digest from blind IDs made all five stale-marks tests fail. |

Ran bounded offline pytest selections covering the three walks, resume and relocation, and the round 4 regressions. The focused comparison passed 43 cases on `a22f1e1`. All 33 selected cases failed with the relevant mutations applied in a scratch copy. The review checkout stayed clean.

I did not verify the full suite, lint, type checks, live providers, real clause timing, Pi behavior, hardware, or recovery after an actual process kill.

SIGN-OFF: APPROVED
