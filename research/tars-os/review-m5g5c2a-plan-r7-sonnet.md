# M5-G5 C2a plan review R7 (Sonnet)

**Findings:** none at P0 to P3 in `19f697b..de1398a`.

**1. Round 6 finding: closed.**
- "correct" is no longer a yes form, so "Please correct." and "Okay, please correct." can't confirm a value.
- "please" is also gone from the list of removed words that still allow a yes. "Please do it." or "Please, sure." can't confirm either.
- "Yes please" still works, because the first look matches it as a listed yes form. "Okay, yes please." still works on the second look.
- The round 6 P3 is closed too: "alright" and "now" are now listed.

**2. Rules and rows: they agree.**
- "Correct.", "Please correct.", "Could you please correct?", "No, okay." and "No, sure." are not answers under §1A.4 and the normaliser.
- "Okay, no." and "No, never mind." still give a no.
- The listed single words match the word openings in `openings.py`, with only "please" left out on purpose.
- No other row in §1A.6 relies on a bare "correct" as a yes. "Yes, that's right." is still a yes form.

**3. New way to store an unconfirmed or unauthorised value: none.**
- The yes set only got smaller.
- Adding "alright" and "now" only lets a real yes form that follows them count ("Alright, yes."). These are the same kind of filler as "okay" and "so".
- The gate vetoes, the reducer's time limit and the write guard are unchanged.

**What I checked:** the diff, both round 6 reports, §1A in full and `src/tarsos/openings.py`. This was a reading-only review: I ran no tests, changed nothing and made no network or robot calls.

SIGN-OFF: APPROVED — The round 6 finding is closed, the changed rules and rows agree, and the diff opens no new way to store an unconfirmed or unauthorised value.
