# M5-G3a implementation review R2 — Sonnet

**Review 1 of 2, M5-G3a round 2, commit `131f421`**

The live code changes and the movement pre-match held up, and I found no defect in either. The tone scorer can still turn a failing run into `pass`, and one round 1 finding is not fixed.

## Findings

**[P1] A top-up can turn a failing tone run into `pass`**
- **Where:** `scripts/m5g3_tone_acceptance.py:394`, `:400-401`, `:416-460`.
- **Cause:** top-up entries are merged into every gate, not only the emotions that had under 12 agreed replies. That covers all three valid-tag rates, web coverage, neutral false positives, precision, and recall of every tone.
- **Plan:** "One top-up of new prompts is allowed for emotions under 12", and "each prompt of the main set, and each reserve prompt actually run, is one entry in every denominator".
- **Failure, reproduced with `score_tone`:**

| Measure | Main run alone | With a top-up eligible for `happy` only |
|---|---|---|
| Verdict | `insufficient_web_coverage` | `pass`, no failed checks |
| Valid tags, all replies | 0.952 | 0.972 |
| Web tool executed | 5 | 20 |
| `curious` recall (not eligible) | 0.53, not proven | 0.89, proven |

- **When it happens:** in the normal operator sequence. A run with a tone under 12 gets a top-up, and that top-up then repairs unrelated failures. Its size is not limited.
- **Also:** `_run_topup` (`:964-969`) refuses a second top-up only into the same `--out` file. A second one into a new file is accepted and can be scored in place of the first.
- **Fix:** let top-up entries add only to the eligible tones' agreed, recall and precision figures, and keep the leak check over everything. Compute the other gates from main plus reserve.

**[P2] An unnamed model is reported as qualified (round 1 finding not fixed)**
- **Where:** `scripts/m5g3_tone_acceptance.py:545-546`.
- **Probe:** 30 replies with no model name give `{'unnamed': {'replies': 30, 'valid': 30, 'qualified': True}}`.
- **Failure:** the evidence says an unidentified model is qualified. Fix brief 1, item 7, says it "never qualifies".
- **Fix:** set `qualified = False` for `unnamed`, and test it with at least 30 replies.

**[P2] A provider stall is not counted as a provider failure**
- **Where:** `scripts/m5g3_harness.py:1036-1041`.
- **Cause:** core's THINK timer (15 s, or 40 s with web) and its 60 s speaking watchdog cancel the turn without setting `provider.error`, and the harness's 180 s timeout is never reached. The HTTP read timeout is 90 s, so it does not fire first.
- **Probe through `run_once`:**
  - A stream that never yields gives `clean_no_answer`, `failures []`, `timed_out False`.
  - `[tone:happy] Partial one. ` followed by a stall gives `answered`, although the turn failed with "speaking watchdog".
- **Failure:**
  - In the tone run and body check a timeout gets no retry, although the plan says "A provider failure is retried once". One slow call can then fail a body question or lower the valid rate.
  - A reply cut off mid-stream counts as a valid answered reply.
  - `final_provider_failures` is undercounted.
- **Fix:** classify a think timeout or watchdog `TurnFailed` as `provider_failure`, and test both cases.

**[P2] Two "observe production" fixes have no test that fails without them**
- **Where:** `scripts/m5g3_harness.py:1058` and `:1060`.
- **Probe:** replacing the recorded `well_formed` with `True` leaves `tests/test_m5g3_live_scripts.py` passing. So does replacing `via_provider` with `True`.
- **Failure:** a later change could count every reply as validly tagged, which is the main gate, or accept a fixed reply in the body check, with the tests still green.
- **Fix:** run an untagged reply through `main(["run", ...])` and assert `well_formed` is False. Run a fixed-path reply through the harness and assert `via_provider` is False.

**[P3] Smaller points**
- `_main_manifest` checks that there are 30 reserve prompts, but not that they are `web` prompts (`:908`).
- `followup` can be run again into a new file, so a failed follow-up can be re-rolled (`scripts/m5g3_body_check.py:413`). This is procedural, like the second top-up.

## Round 1 findings

| Finding | Status |
|---|---|
| Empty or tag-only replies retried | Fixed; a test catches it. Timeouts are a separate problem, see P2 |
| Character check not scorable; missing marks passed | Fixed; tested |
| Delay passes unfinished or half-run file | Fixed; tested |
| Up to four attempts per delay side | Fixed; tested |
| Torn line swallows the next result | Fixed; tested |
| Seeded history dropped | Fixed; tested |
| Default persona instead of stored one | Fixed; tested |
| Rule 3 and leak check used a recomputed filter | Fixed in code; `well_formed` recording is untested (P2) |
| Body provenance judged by model name | Fixed in code; harness recording is untested (P2) |
| Unnamed model and web evidence misattributed | **Not fixed** for unnamed qualification; native search is now reported |
| Clause age started after the send | Fixed; tested |
| Switch-off compared with the new code only | Fixed by a stored fixture |
| Reserve size and complete main set | Fixed |
| Follow-up file not scorable | Fixed; tested |
| Sheets carried prompt ids; partial replies drawn | Fixed |

## The other points in the brief
- **Live code:** submission time is taken before the send, and age and live turn are checked after it. I found no problem.
- **Movement pre-match:** I found no case where it says "no match" and the full lookup would match, or where it lets through something the full path refuses.
  - It reads user files and the registry each time, and eligibility, approval and binding are still computed fresh on a match.
  - Registry reads and writes validate against the same set of names as before.
  - The one theoretical gap is a calibration change that keeps both file size and mtime. It would only skip repeating the shipped compile checks.
- **Tests:** three old script test names are gone, and each has a renamed equivalent. The tone-wiring changes wait for the turn to end and do not weaken the assertions.
- **Copy without `.git`:** `resolve_commit` refuses without `--commit` and accepts a 40-character one, and the code hash works.

## What I ran
All of it offline, in a copy of the tree under `/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/1da2eafa-3d74-4d19-86f9-bd42847ae8cb/scratchpad/`:
- The live-scripts, voice pre-match, tone-wiring and switch-off parity test files: all passed.
- Probes of top-up scoring, per-model qualification, and real core turns with a fake provider, including stalls.
- One-line mutations of the round 1 fixes; the survivors that matter are reported above.

## Not verified
- The full suite, mypy and ruff.
- Timing on the Pi or laptop, including the 0.88 s lookup improvement.
- That the switch-off fixture really was recorded from `290f358`.
- A whole operator sequence from start to end by hand on a copy without `.git`.
- Any live provider behaviour.

SIGN-OFF: REJECTED — a top-up counts toward every gate and can turn a failing tone run into `pass`, and unnamed models are still reported as qualified.
