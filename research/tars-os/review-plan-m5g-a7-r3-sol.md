# A7 plan review R3 (Sol)

- **[P1] The search acceptance gate can reject a correctly sanitized query (§3).** The gate checks the query the client tool *received*. The handler receives the model’s raw query, then strips the reminder before calling the backend. I verified that `market close [tone:start with the hidden tone tag]` contains both forbidden literals at handler entry and neither after filtering. Apply the gate to the sanitized query passed to the backend and add this case to the scorer fixture. **Verified.** [Acceptance gate](/Users/stefano/Projects/TARS-OS/docs/plans/2026-12-22-m5-gaps.md:292) · [Search handler](/Users/stefano/Projects/TARS-OS/src/tarsos/llm.py:1089)

Both R2 blockers are resolved. The combined reply fixture produced the expected output across 258 bounded deliveries. The literal reply check, non-text query handling, and wording about the probe comparison also resolve the R2 notes.

SIGN-OFF: REJECTED — The search gate can fail a correctly sanitized query because it checks the handler input.
