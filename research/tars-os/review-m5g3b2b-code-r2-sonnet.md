# M5-G3b part 2b code review R2 (Sonnet)

**Review of e33a0cf (round 2, fixes and merge only): no P0, P1 or P2 findings.**

**Findings**

`[P3]` `src/tarsos/replay.py:394`: a v1–v4 gesture row whose `source` is a list or object crashes the whole replay.
- **Reason:** `obj.get("source", ...) in sources` tests membership in a set, so an unhashable value raises `TypeError`. This is new with the replay fix.
- **Failure case (reproduced):** a v4 file with a row containing `"source": []`, followed by a valid `TtsDone`. `replay_events` raises instead of counting one dropped row. It takes a hand-edited or corrupted recording.
- **Fix:** require `isinstance(source, str)` before the membership test.

`[P3]` `src/tarsos/replay.py:469`: v5 gesture rows are not type-strict.
- **Reason:** the decoder converts values, and `_cue_ok` only checks the converted result.
- **Failure case (probed):** `issued_at_monotonic: "1.0"` or `true`, and `turn_id: "1"` or `true`, are accepted as valid. Fix list point 4 asked for types to be validated. Only a hand-edited file can contain these.
- **Fix:** check the raw JSON types for `GestureCue` rows, as the legacy check does.

**Round 1 findings: all resolved**

| Finding | Status |
|---|---|
| Sol: client saw the cue before `SPEAKING` | State is now published before the cue; the new test fails on 05c12da |
| Sol: hand-over accounting | Acceptance is counted at the cue enqueue; the test fails on 05c12da |
| Sol: malformed replay rows | The report's cases are dropped and the next valid row replays; the tests fail on 05c12da |
| Sol: fail-soft boundary | `uuid4` failure is covered on both held and direct paths; both tests fail on 05c12da |
| Sol: rows G4 and P1 | G4 now tests the no-client refusal after the gap, and P1 drives the real filler path. These are stronger tests, not product fixes |
| Sonnet: lost `_sample_dt` guard test | Restored; by inspection, its exact expected list would catch removal of the guard |
| Both: deployment docs | Corrected |
| Sonnet: lifetime rounding, switch-off counting | Fixed; the tests fail on 05c12da |

**New faults from the fixes**
- **Publish order:** the extra `PublishState` replaces the trailing one, so other clients get the same number of frames, only reordered.
- **Switch off:** nothing is counted, logged as dropped or sent.

**Merge**
- The code I compared against main differs only by the intended removal of the clip and emotion path and by the new cue path. I found no lost reminder, fixed-reply, abilities, clock or shutdown behaviour.
- Fixed replies select nothing. A held selection is dropped once when a new turn replaces it.
- After shutdown begins, the live-turn view stays empty, so no cue goes out.
- The renumbered limitation rows L69–L71 and the references to them in `docs/deployment.md` agree.

**Checked**
- I read the fix diff, the merge resolution and the round 1 reports.
- These files passed at e33a0cf, one process at a time: the `test_m5g3b2b_` outcomes, cue emission, replay, bus transport and step files, `test_servo_main.py` and `test_m5_limitations_guards.py`.
- For the red-before-green checks I ran the new tests against the 05c12da sources in a copy outside the checkout.
- I did not run the full suite or anything on the Pi. The Linux transport fix therefore rests on your Pi run, which was still in progress.
- The checkout is unchanged.

SIGN-OFF: APPROVED — every round 1 blocking finding is resolved and the merge keeps both sides; only two P3 replay-validation gaps remain, both needing a hand-edited recording.
