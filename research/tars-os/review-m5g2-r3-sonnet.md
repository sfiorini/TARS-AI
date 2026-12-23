# M5-G2 implementation review R3 (motion) — Reviewer 1 (Sonnet)

# M5-G2 implementation review, round 3 (motion part), Reviewer 1, commit `ac419e0`

Seven of the eight round 2 items hold. Item 4 does not: a check-only tick can still delay the over-current fault. The committed test passes because it only simulates a 40 ms write latency.

## Findings

**[P2] A check-only INA260 reading can still delay over-current detection**
- **File:** `src/tarsos/servo.py:1497` (`_sample_ina260`); test `tests/test_ina260_check_schedule.py:25`.
- **Claim:** fix item 4 requires that a check never delay detection compared with no check-only tick. It still does.
- **Analysis:**
  - The new guard skips only check readings that are too early to count.
  - A check reading that does count still moves the counted schedule to its own time.
  - The next frame reading can then fall under 50 ms after it and not count. If the current rose between the two, the first high count comes later.
- **Evidence:** real `ServoLoop` with a virtual clock, simulated INA260 and watchdog, using the committed harness with only the write latency changed. Times are when the fault is raised.

| Write latency | Current rises at | `54e5acc` | `ac419e0` |
|---|---|---|---|
| 5 ms constant | 0.57 s | 0.671 s, 20 bursts | 0.701 s, 22 bursts |
| 0 and 5 ms alternating | 0.57 s | 0.756 s, 26 bursts | 0.851 s, 31 bursts |
| mixed, 5–70 ms | 0.39 s | 0.576 s, 7 bursts | 0.691 s, 10 bursts |

- **Scale:**
  - In a sweep of 880 latency and rise-time combinations, 117 faulted later, or after more bursts, than the same loop with check-only INA260 reads suppressed. The worst delay was 115 ms.
  - At 5 ms, which I estimate is close to a real I2C burst, the times are the same as at `4a6068e`, before this fix.
- **Recommendation:**
  - Make a check-only INA260 read never count and never advance `_last_ina260` or `_last_ina260_sample_at`; it can still apply the hard ceiling and battery cutoff. Skipping INA260 on check-only ticks would also work.
  - Parametrize the test over several latencies, including about 5 ms and an irregular pattern.
- **Confidence:** verified.

**[P3] The arm state machine differs slightly from its description** (`src/tarsos/talk_validator.py:232`)
- **One-way beat accepted:** the main arm moves to a second value, then the forearm stows without the main arm returning. L52 says a beat that does not return is refused. The move is still counted and nothing is pumped, so I see no safety effect.
- **Two-step raise refused:** raising the forearm in two steps and then raising the hand is refused as "one arm joint beats at a time", although it follows the plan's order.

**[P3] A warning with a comma selects the goodbye gesture** (`src/tarsos/emotion.py:150`)
"Take care, the floor is wet." selects `talk_goodbye`. This follows the structural rule in the fix brief, and nothing moves until G3.

## Round 2 items

| Item | Result |
|---|---|
| 1, arm grammar | Fixed. An exhaustive search (four values per joint, up to 11 moves) found no accepted order where a joint leaves or returns to rest twice, two joints reverse more than once, or the reversal count runs past the limit. All three of Sonnet's cases are refused. |
| 2, legacy approvals | Fixed. A legacy record is listed, revocable and never dispatchable through `approval_status`, and it leaves other approvals alone. |
| 3, first paired frame | Fixed. A sweep of 500 synthetic calibrations (477 admitted) on the real loop with irregular latency found no cap or family violation, and every admitted run ended at standing. Shipped emitted ticks after the first observation match `4a6068e` at 0 and 40 ms latency. |
| 4, INA260 schedule | **Not fixed** (P2 above). |
| 5, owner wiring | Fixed. Passing `None` now fails `test_owner_passes_the_height_pairing_for_each_family`. |
| 6, farewells | Fixed for both of the brief's lists; see the P3. |
| 7, stray `talk_*` file | Fixed. |
| 8, TTS test | Sound. Both orders are forced, both long writes are still checked and `tts.py` is unchanged. |

## Test runs
- The ten relevant test files passed at `ac419e0` with two skips (run with `-k "not embed"`).
- Run against the `4a6068e` source, the new tests fail for items 1, 2, 3, 4, 6 and 7.
- I did not run the full suite, mypy or ruff.

I changed nothing in the repo or in `wt-plan`; probes and mutations ran on copies in my scratch directory. One slip: a probe command copied `test_talk_parity.py` into `/tmp` and then removed `/tmp/test_talk_parity.py`, so any earlier file of that name there is gone.

SIGN-OFF: REJECTED — a check-only INA260 reading still delays the over-current fault at write latencies other than the single 40 ms the new test covers, so round 2 item 4 is not fixed.
