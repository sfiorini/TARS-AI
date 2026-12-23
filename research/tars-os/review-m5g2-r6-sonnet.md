# M5-G2 implementation review R6 (Sonnet)

**M5-G2 implementation review, round 6, Reviewer 1, commit `48286f0`**

I found no P0, P1 or P2 problem. The round 5 findings are fixed, and the fixes introduced no motion-safety regression that I could find.

## Round 5 findings

| Item | Result |
|---|---|
| Stale sample behind a slow MODE read (P1) | **Fixed.** The check runs inside the driver's write lock, after the gate reads and just before `write_burst`, for both frame bursts and staged bursts. A refusal writes nothing and does not trigger re-init or the per-channel fallback. |
| Check before each burst untested (Sonnet P2) | **Fixed.** Removing it now fails the slow `targets_fn` test. |
| Check-only tick untested | **Fixed.** Removing the gate on check-only ticks fails its own test. Removing the call from `run()` fails the parity tests. |
| Farewell tail | **Fixed.** `Take care, $%!` and `Take care, Émile42.` select nothing, with tests that fail without each half of the fix. It has one side effect, the first finding below. |
| Cancellation during cleanup | Kept as is, as the brief says. I found no concrete failure in TARS-OS, and the docstring and test match the code. |

With `before_write=None` the driver behaves as before. Uncapped arms pass `None` in both paths. The staging reference is the last counted sample or, if there is none, the start of the latest `_check_safety` read, and a missing reference refuses.

## Findings

**[P3] Ordinary sign-offs with an ellipsis, emoji or parenthesis no longer select `talk_goodbye`**
- **File:** `src/tarsos/emotion.py`, `_closed_part`.
- **Claim:** the stricter rule also covers the text right after the farewell phrase, not only later parts.
- **Analysis:** any leftover token that is not a plain word now leaves the part open. This fails on the safe side, since no gesture is selected from the word rule.
- **Evidence:** these were goodbyes at `9d50fb5` and are not now: `Goodbye…`, `Goodbye 👋`, `Goodbye :)`, `Good night 🌙`, `See you tomorrow ;)` and `Goodbye (for now).`. `**Take care!**`, `"Take care."` and `Take care…` also select nothing.
- **Recommendation:** if these should count, treat trailing `…`, emoji and closing quotes or asterisks as empty, keeping `$%` and digits open. Otherwise accept it.
- **Confidence:** verified.

**[P3] Two new behaviours have no test that fails without them**
- **Files:** `src/tarsos/servo.py`, the `except BurstRefused` handler and `_staged_write_fresh`.
- **Evidence:**
  - Removing the `return` after `_refuse_stale_write` fails none of the burst-gate, stale-gate, check-schedule, parity or velocity-cap tests. No test asserts that position, velocity and frame count stay put after a refusal.
  - Setting the fallback to `reference = None` (no counted sample yet) also survives the burst-gate, stale-gate, check-schedule and emotion tests.
- **Impact:** low. A refusal faults the loop, which then stops cleanly, and losing the fallback would only make staging refuse more often.
- **Recommendation:** assert that positions and `_frame_count` are unchanged in the slow MODE read test.
- **Confidence:** verified.

## What I ran
- **Tests:** 929 passed across the burst-gate, INA260, emotion, servo, talk and maintenance files. `ruff check` on `src` and `tests` is clean.
- **Mutations:** I removed the new checks one at a time. All were caught except the two above.
- **Random probe:** 1,500 simulated capped arms with slow MODE reads, slow or failing INA260 reads and frame bursts. No burst started on a sample or staging reference older than 200 ms. 517 runs hit a driver refusal, and each ended faulted.
- **Not run:** the full suite, `mypy`, anything on the Pi or Python 3.12, and no hardware.

I changed nothing in either checkout. Mutations and probes ran on a copy in `/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/6d3f2615-36d7-4ce4-8f73-8291621f51fd/scratchpad/r1`.

SIGN-OFF: APPROVED
