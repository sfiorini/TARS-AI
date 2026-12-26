# M5-G3b part 2b code review R3 (Sol)

[P3] A hand-edited v5 row can bypass strict cue validation. Prefixing `raw` with a UTF-8 BOM makes the string parser reject it, but the byte decoder accepts it. I reproduced a cue with `"issued_at_monotonic": "100"` emitting `PlayGesture` and advancing the watermark past the next valid `TtsDone`. Validate and decode the same parsed payload, or drop rows that fail the first parse. [replay.py:390](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/replay.py:390)

[P3] The new outer JSON error handler runs after `_load_session` has already parsed each row. An outer row with a 5,000-digit `now` still raises `ValueError` and prevents the following valid row from replaying. Apply the same exception handling in `_load_session` and test the outer row directly. [replay.py:251](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/replay.py:251)

[P3] The guide says the servo records the cue, but `TARS_MOTION_ENABLED=0` drops it before the runtime records its ID. Qualify the sentence to cover cues processed with motion enabled. [deployment.md:1990](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/docs/deployment.md:1990)

Both round-two blocking findings are resolved. I confirmed that both replay regressions and the table guard fail at `e33a0cf`. At `f4d64a6`, 164 focused tests passed. The guide’s session enable requirements match the CLI and owner dispatch, and the checkout stayed clean.

SIGN-OFF: APPROVED — the round-two blockers are fixed, with only non-blocking replay edge cases and a documentation qualification remaining.
