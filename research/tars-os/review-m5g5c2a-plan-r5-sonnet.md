# M5-G5 C2a plan review R5 (Sonnet)

**Findings**

**[P3] §1A.3 "One normaliser": the new limit also drops natural refusals.**
- **Reason:** the second look now rejects "no" forms, as well as "yes" forms, after a removed lead. Blocking only "yes" was enough to close the round 4 finding.
- **Cases:**
  - "No, never mind.", "No, cancel." and "No, no." are not listed no forms as whole sentences. "no" is removed as a lead, so what remains no longer counts.
  - "Okay, no." can fail the same way, if "no" is treated as a lead once "okay" is gone.
- **Effect:** TARS doesn't say "Okay, nothing changed." The sentence is either dropped or goes to the model as ordinary talk. Nothing is stored.
- **Proposed text:** "A lead is removed only when words follow it. After a removed lead a no form, a NAME or a VALUE counts; a yes form never does." This can wait; it doesn't block.

**The three questions**
1. **Round 4 finding closed:** yes. "No, okay.", "No, sure.", "No, do it." and "sorry, okay" aren't yes forms as whole sentences. Each loses a lead at step (2), so the second look can't turn what remains into a yes. The same holds with an opening in front, as in "Okay, no, yes."
2. **Rules and rows agree:** yes. The new row follows from the rule. "Yes, that's right." and "No." are matched on the first look. "okay, yes" removes only an opening, so it still counts. "no, 50 percent" and "okay, fifty" still give a VALUE. This also matches the gate list in §1A.4.
3. **New way to store an unconfirmed or unauthorised value:** none. The change only narrows which yes and no forms count. The NAME and VALUE path after a lead existed in substance before. The gate vetoes and apply conditions are unchanged.

**What I checked:** the diff `a471422..4170da7`, both round 4 reports, §1A in full and `src/tarsos/openings.py`. This was reading only: I ran no code or tests and changed nothing.

SIGN-OFF: APPROVED — the round 4 finding is closed, the rules and rows agree, and no new path stores an unconfirmed value; one P3 does not block.
