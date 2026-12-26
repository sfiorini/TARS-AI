# M5-G3b part 2b code review R1 (Sonnet)

**Findings: code review of M5-G3b2b, round 1 (commit 05c12da against 242c99c)**

I found no way for a cue to go out wrongly. The two blocking findings are a lost test and false documentation.

**[P2] `tests/test_servo_main.py`: the only test of a live servo-loop guard was deleted**
- **Where:** `src/tarsos/servo_main.py`, `_sample_dt`. The removed test is `test_sample_clock_epoch_change_never_yields_negative_sample_dt`.
- **Reason:** the deleted-tests table says the audio sample clock "fed the clip path only". `_sample_dt()` still runs on every 50 Hz tick and feeds `mixer.step`, which raises on a negative value.
- **Failure case:** `tars-audio` restarts, so the epoch changes and the sample index goes back to 0. A later change that breaks the clamp would raise `ValueError` in the servo loop, and no test would catch it.
- **Checked:** in a scratch copy I replaced the guard with `if last is not None:`. All of `test_servo_main.py` still passed.
- **Fix:** restore the test without `PlayGesture` or the clip library. Drive `targets()` across an epoch change and a rewound index, and assert that `sample_dt` is never negative.

**[P2] `docs/deployment.md`: statements this diff made false**
- **Line 1667:** "`TARS_MOTION_ENABLED` `0`: core mints no gesture cues". Core no longer reads any motion dial. With `TARS_MOTION_ENABLED=0` and `TARS_COSPEECH_MOTION=1`, core still sends cues.
- **Failure case:** an operator uses that variable to turn cues off. Core still sends them, starts the 15 s gap, and a stop with no owner answers "can't confirm".
- **Line 1670:** "every applied emotion cue refreshes it". No emotion cue exists, and the TTL has no effect (L62).
- **Lines 50-53:** the sequence runner is said to refuse "an active gesture, or an emotion TTL". Both checks were removed.
- **Also missing:** the fix list's note that core no longer refuses bad `TARS_MOTION_*` values while the servo still does.
- **Fix:** correct these rows and add that note. Name `TARS_COSPEECH_MOTION` as core's only cue switch.

**[P3] `src/tarsos/core.py`, `_talk_cue_check`: the lifetime can exceed 1.0 s by rounding**
- **Reason:** `expires = now + 1.0` does not guarantee `expires - now <= 1.0`. The owner refuses anything above 1.0 (`talk_cue.py:86`).
- **Failure case:** `now = 63.467814613457215` gives a lifetime of `1.000000000000007`. Core counts the cue, and the owner will refuse it in part 2c.
- **How often:** only when `now + 1.0` crosses a power of two, so it is rare.
- **Fix:** after computing `expires`, step it down with `math.nextafter` while `expires - now > CUE_MAX_LIFETIME_S`.

**[P3] `src/tarsos/core.py`, `_note_talk_clause` and `_sync_talk_cue`: drops are counted with the switch off**
- **Reason:** the age and not-live drops run before the switch check.
- **Failure case:** with `TARS_COSPEECH_MOTION` unset, a slow clause still raises `talk_dropped` and logs "talk cue not sent". The reply itself is unaffected.
- **Fix:** skip the count and log when the switch is off, or say that the counter covers selections.

**What I checked**
- **Single step:** no await, callback or task sits between the check and the enqueue. The `SPEAKING` state is enqueued before the cue for both held and direct selections.
- **Stop, tap, wake, barge-in, turn change:** each is refused by the live-turn, state or bar checks.
- **One cue and the gap:** the pending selection is consumed in the same step. The first selecting clause decides. The gap starts only when a client accepts the cue.
- **Gates and tone labels:** they match the contract and the settled answers.
- **Failures and switch off:** I found no path that delays or fails the reply.
- **Bus and replay:** a client cannot inject a cue, and the fields match `TalkCue`. The v5 reader and the no-op handling of old rows look right, and the recorder never appends to an old file.
- **Removal:** apart from the test above, I found no caller of anything removed and no protection lost in the servo loop.
- **Tests run:** the six new `test_m5g3b2b_*` files pass, one process at a time. I did not run the full suite.

SIGN-OFF: REJECTED — the core cue path holds, but the deletion removed the only test of a live 50 Hz servo-loop guard, and `docs/deployment.md` still says `TARS_MOTION_ENABLED=0` stops core's cues, which is now false.
