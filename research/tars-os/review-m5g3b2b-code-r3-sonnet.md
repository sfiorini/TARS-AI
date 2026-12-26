# M5-G3b part 2b code review R3 (Sonnet)

**M5-G3b part 2b, round 3 review of f4d64a6: no P0, P1 or P2 findings.**

**Round 2 findings: all resolved**

| Finding | Status |
|---|---|
| Both reviewers: `"source": []` raised `TypeError` | Fixed. The source must be a string before the set lookup, and the v4 type table covers it |
| Both reviewers: v5 fields were coerced (`"100"`, `true`, `"1"`) | Fixed for normal JSON rows, with a table of wrong types for every field followed by a valid `TtsDone`. One constructed bypass remains (P3 below) |
| Sol: paragraph split the servo environment table | Fixed. The table is whole, and the new guard test checks it holds every `TARS_SERVO_*` and `TARS_MOTION_*` name |
| Sol: guide said a session opens with the switch off | Fixed. The sentence now matches `_conversation` and `_handle_sync` |

**Finding**

`[P3]` [replay.py:387](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/replay.py:387): a `raw` string that starts with a byte-order mark skips the strict type check.
- **Reason:** `json.loads` rejects a leading BOM on a `str`, so `_raw_gesture` returns None. `decode` then parses the encoded bytes, accepts the BOM and coerces the values.
- **Failure case (reproduced):** a v5 row with `"\ufeff"` before the object and `issued_at_monotonic` as a string replays as valid (`replayed=1, dropped=0`). The recorder never writes a BOM, so only a hand-edited file can contain one.
- **Fix:** drop a `raw` that starts with `"\ufeff"`, or have `_raw_gesture` parse the same encoded bytes that `decode` gets.

**New faults from the fixes:** none that blocks.
- **Valid recordings:** the recorder writes each checked field with its exact type, so valid rows still replay under the settled rules. The control rows for v4 and v5 pass.
- **Malformed rows:** the new drops happen before the timestamp moves, and each is counted.
- **Guide:** I checked the switch, session, endings and environment sentences against `motion_cli`, `conversation`/`talk_cue`, `maintenance_owner`, `servo_main` and `core`. I found no false sentence.

**Checked**
- I read the fix diff, both round 2 reports and the fix list.
- `tests/test_m5g3b2b_replay.py` and `tests/test_m5_limitations_guards.py` pass, run one at a time.
- I did not re-run the new tests against the old sources. That the `"source": []` and `"100"` cases failed before is supported by both round 2 reproductions.
- I did not run the full suite or anything on the Pi. The checkout is unchanged.

SIGN-OFF: APPROVED — every round 2 blocking finding is resolved and the fixes bring no blocking fault; one P3 remains that needs a hand-edited recording.
