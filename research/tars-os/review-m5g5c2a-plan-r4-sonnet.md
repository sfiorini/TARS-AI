# M5-G5 C2a plan review R4 (Sonnet)

**Findings**

**[P2] §1A.3, "One normaliser", second look for an answer: a sentence beginning with "No" can now count as yes.**
- **Reason:** round 4 looks for a standalone answer "again after step (4)". Step (2) has by then removed the lead, and the leads include "no" (also "I said", "and", "sorry"). Before this diff, nothing looked for a yes after the lead was removed.
- **Case:** TARS asks "Did you mean humor 4 percent?" and the owner says "No, okay." The whole text is not a listed yes or no form. Removing "no" leaves "okay", which is a yes. The gate uses the same normaliser for `is_settings_answer`, so humor 4 is stored. "No, sure." and "No, do it." behave the same way.
- **Proposed text:** "The second look takes a yes form only if step (2) removed openings but no lead; after a removed lead only a NAME or a VALUE counts." Add a row: question open, "No, okay." → not an answer, nothing changed. "okay, yes", "okay, fifty" and "no, fifty" still work.

**Round 3 findings: all closed**
- **Numeric spans (both reviewers, P2):** signs, decimal marks and separators are now taken as one token before punctuation is removed. Such a token is never a VALUE. The new row covers "No, 7,5 percent", "7.5", "-50" and "minus five".
- **"Okay, yes." (Sonnet, P3):** closed by the second look, which causes the finding above.
- **Wording of 1A.4 (Sonnet, P3):** fixed as proposed.

**Rules against rows:** the new row agrees with the normaliser rule, the VALUE definition and gate rule (c). "minus five" becomes a signed number at step (4), so it is still not a VALUE. The review record entry matches the two round 3 reports.

**What I checked:** the diff `68fbda7..a471422`, both round 3 reports, §1A.3, 1A.4 and 1A.6, `openings.py`, and the number handling and parser in `persona.py`. This was reading only: I ran no code or tests and changed nothing.

SIGN-OFF: REJECTED — the new second look for answers can turn "No, okay." into a yes and store the asked value.
