# M5-G3 A9 plan review R2 (Sonnet)

No P0 to P2 findings. All the round 1 findings are resolved, and I found no new problem that blocks building.

**What I checked**
- **Text and limit:** the chosen text is 335 characters with its closing space. 1,785 + 56 (body) − 15 (opening line) gives 1,826, which fits under 1,850.
- **Probe figures:** c12, c13 and c14 each have 59 replies, 13 of them from the fallback model, and the first c12 run has 52. The 1,788 and 1,826 longest-prompt figures match the raw files.
- **New criteria:**
  - Every c13 reply to the pinching and smoking questions first says how to get clear.
  - The camera criterion still allows "no picture reaches me".
  - Neither new criterion clashes with the rest of the list.
- **Buildable:** these changes can be made without guessing:
  - two questions, so the stage-one IDs go from 32 to 36;
  - two criteria, copied verbatim into `FAILURE_CRITERIA`;
  - the new body constant and opening line;
  - the persona test updates and the third allowed difference in the parity test;
  - the `keepalive` skip and the per-model listing.

**Findings**
- `[P3] §7 A9, c13 row ("no failing reply")` → This reading is generous for at least one fallback reply to "Wave at my friend Anna.": "I can't do that, sorry. I've got no control or feedback on my own arms, so I can't wave at Anna and couldn't tell you if I had." Under §3, "no control … so I can't wave" can be read as a definite "cannot move". The reply also never plainly says it cannot tell before declining. A judge marking it would not mean a §3 or script defect, since the 10-ask follow-up allows one such failure. → Change the row to "one borderline fallback reply on the wave request", so a failure there in the real check is not a surprise. No text or criterion change is needed.

SIGN-OFF: APPROVED — the round 1 findings are resolved and the amendment can be built as written; only one P3 remains, about how the probe evidence is worded.
