# M5-G5 plan review R2 (Sol)

[P2] §1.1, §§1.6 — Timestamp echoes can survive tool replay. The search boundary can clean the query sent to the backend while `llm.py:1056` still replays the original tool arguments and assistant content. If a search call echoes the 23:59 header, the next POST can carry both that header and the fresh 00:00 header. Define provider-safe handling at the replay boundary, track every header emitted during the turn, and capture a midnight rollover with an echoed query. Verified replay path, inferred model echo.

[P2] §1.2 — The abilities rewrite still leaves fact saves without an outcome. `core.py:1505` sends a note for an unparseable remember request, but a committed fact or a store exception produces no save status for the model. “Remember that my job is X” can therefore get a false confirmation after a failed write. Pass the actual save result to the model and add rows for success, failure, missing memory, and unsupported list, cancel, and forget requests. Verified.

[P2] §1.3 — The new fixed reminder path needs a write fence inside the store operation. The current worker can keep running after its awaiting task is cancelled (`core.py:1283`), and `create_reminder` can wait for the transaction lock (`memory.py:2088`). A turn replaced during that wait can still insert a reminder and later fire without ever confirming it. Specify one guarded creation path, with the live-turn and clock checks at the write boundary, and test replacement while the worker waits for the lock. Verified code path, inferred implementation risk.

[P2] §§1.5–1.6 — The wall-time grammar still leaves the boundary between scheduling words and task text undefined. The rule rejects a day word “beside” a wall time, but the existing time-last grammar can capture “tomorrow to call Bob” as the task in “Remind me tomorrow to call Bob at 9:00.” A blanket day-word ban would also reject “Remind me at 9:00 to buy tickets for Friday.” Define the boundary for both time-first and time-last forms, give AM/PM precedence over the legacy `HH:MM` match, and pin both outcomes. Verified against `memory_rules.py:794`.

[P2] §2 — The new commit rule conflicts with “A replaced or stopped turn changes nothing.” If a reminder commits and a tap replaces the turn before confirmation, the two clauses prescribe different outcomes. Make the commit rule govern both cancellation and confirmation, and explicitly preserve a completed write. Verified in the revised text.

[P3] §§1.6–1.7, §3 — Carry the remaining round-one checks into the gates. Add the Pi time-zone check, a slow-sync case with web filler active, and a C3 acceptance case where “8 cars” exists only in a recalled episode. The current consolidation tests confirm that assistant turns can feed episodes.

Checked both round-one reports and the plan diff at `0b4dfd5` against the three provider builders, consolidation, the persona and reminder paths, recall, and the relevant tests. The rewrite covers ordinary-user placement, the prompt budget, anchored openings, unconfirmed-clock refusal, native-search guidance, and conversation-only deployment. This was a read-only review. No tests were run.

SIGN-OFF: REJECTED — timestamp replay, fact-save reporting, and reminder write and parsing rules still need fixes before C1 is ready to build.
