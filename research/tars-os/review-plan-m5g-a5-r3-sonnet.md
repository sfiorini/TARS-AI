# M5-G plan amendment A5 review R3 — Reviewer 1 (Sonnet)

**Reviewer 1, A5 round 3.** All the R2 findings are resolved, and I found no P0 or P1. §2, §3 and §6 agree.

| R2 finding | Status |
|---|---|
| A held result outlives its clause (Sol P1) | Resolved. `clause_expires_at` covers word-rule and model selections, is re-checked on entry to `SPEAKING`, and caps the cue expiry. It fits the ≤1.0 s cue contract, and a test is listed. |
| Recall benchmark may never overlap; promotion ignored recall (Sol P2) | Resolved. Sample count, forced overlap, invalid-run rule and second check are all stated. |
| Question limitation contradicts the selector (Sol P2, Sonnet P3) | Resolved. §6 now matches the §2 order. |
| Label definitions missing; clauses not durable (Sonnet P2) | Resolved. Both files are on `main`. The 438 clauses match the evidence rows exactly in text, label and order. |
| Switch, tie-break, overlap measure, evidence wording (Sonnet P3) | Resolved. `TARS_EMOTION_MODEL` defaults to 0, and ties and Jaccard are defined. The "mean recall, not every class" wording matches the §7 table. |

I reran `emo_nested.py`, and the four head rows match §7. I did not re-check the lexicon rows or the Pi timings, and I did not relabel the training clauses.

## Findings

**[P3] The plan no longer says what a failed recall check does / §3 Contention**
- **Claim:** The plan says recall priority is "checked" at submission and at promotion, but not what happens to the clause when a recall is pending.
- **Analysis:** R2's text said "nothing is submitted while a recall is pending", and the rewrite dropped that sentence. The clause could be held until the recall finishes or discarded, so the "pending promotion during a recall" test has no stated expected result. "Recall waits for at most the one inference in flight" still rules out starting a new one, so this does not block.
- **Evidence:** the §3 Contention bullet and its Tests line.
- **Recommendation:** Add: "While a recall is pending nothing starts; the clause stays in the pending slot and is dropped if its 0.5 s deadline passes."
- **Confidence:** high.

SIGN-OFF: APPROVED
