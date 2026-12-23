# Code review A11 R2 (Sonnet)

No findings (no P0, P1, P2 or P3).

Both round 1 points are resolved:
- **Acceptance trigger:** `docs/deployment.md:126-128` now names a change of the models behind the route, even under the same route name, as a trigger for a new run.
- **Fallback model:** lines 128-129 state that the present fallback is not qualified and that this does not block. That matches plan §3 ("Route (A7)" and A11).

The other new statements also check out:
- **Run instructions:** the script exists, its Pi scratch copy instructions match, and plan §3 has the cited "Exit, emotion (A6), live acceptance" heading.
- **L49 wiring:** `_run_turn` passes the provider stream through `filtered_stream` on every LLM reply. The clause hook (`_note_talk_clause`) only records the selection in memory.
- **L49 status:** the accepted emotions, two failed attempts, 6 of 49 for `gemini-3.5-flash-lite`, disabled `curious` and `excited`, and the rerun duty all match plan §3 and §7 (A11).

This was a read-only check of the diff, plan and source. I ran no tests, since the change is documentation only.

SIGN-OFF: APPROVED — both round 1 points are resolved, the new statements match the plan and code, and I found nothing new that is wrong.
