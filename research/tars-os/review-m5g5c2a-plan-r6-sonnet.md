# M5-G5 C2a plan review R6 (Sonnet)

Round 6 review of `19f697b`, §1A.

**[P1] §1A.3 "One normaliser": "please" still lets a request to correct count as a yes**
- **Reason:** the new list of single words whose removal still allows a yes includes "please". "correct" is a yes form.
- **Case:** TARS asks "Did you mean humor 75 percent?" and the owner answers "Please correct." (or "Okay, please correct.").
  - The first look finds no standalone form.
  - `strip_openings` removes only "please", leaving "correct". I ran it to check this.
  - The second look therefore takes it as a yes. The gate lets it in even with an UNKNOWN speaker, and humor 75 is stored without a confirmation.
- This is the same failure as the round 5 finding, reached through a word opening instead of a phrase opening.
- **Proposed text:** "the second look takes a yes form only if nothing but the single words okay, ok, so, well, um, uh, hey or tars was removed; after a removed 'please', phrase opening or lead … a yes form never."
  - "Yes please" is unaffected, because it is a listed yes form and the removal only strips leading words.
  - In the §1A.6 "not an answer" row, add "Please correct."

**[P3] §1A.3, same sentence: "alright" and "now" are missing from the list**
- `openings.py` also removes these two as single words, so "Alright, yes." is no longer a yes. This fails safe, since nothing is stored.
- **Proposed text:** add "alright" and "now" to the list, or say the omission is deliberate.

**The three questions**
1. **Round 5 finding closed:** yes for the reported case. "Could you please correct?" loses a phrase opening, so it can no longer become a yes, and the new row covers it. The "please" variant above is still open.
2. **Changed rules and rows agree:** yes.
   - "No, okay.", "No, sure." and "Could you please correct?" are not answers.
   - "Okay, no." gives a no, because "no" has no words after it and so is not removed as a lead.
   - "No, never mind." gives a no from "never mind" once the lead is removed.
   - "okay, yes" and "okay, fifty" still work.
3. **New way to store an unconfirmed or unauthorised value:** the diff adds no new route. Allowing a no, NAME or VALUE after a lead or phrase opening does not loosen the apply conditions or the gate vetoes. The "please" route remains in the changed rule.

**What I checked:** the diff `4170da7..19f697b`, both round 5 reports, §1A in full and `openings.py`. I ran `strip_openings` on sample replies. I ran no tests, changed nothing and made no network or robot calls.

SIGN-OFF: REJECTED — "Please correct." still becomes a yes under the changed rule and would store the proposed value without confirmation.
