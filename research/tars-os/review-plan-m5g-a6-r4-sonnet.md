# M5-G plan amendment A6 review R4 — Reviewer 1 (Sonnet)

**TARS-OS plan amendment A6, review round 4 (Reviewer 1)**

I reviewed `9b5aaa2..main` read-only; it changes only the plan file. `rep2.py` and `rep3.py` reproduce the §7 figures. There are no P0 or P1 findings.

## Round 3 findings

| Finding | Status |
|---|---|
| Delay rule passed a measured slowdown (Sol P1, Sonnet P2) | Resolved. The pass rule is now on the upper bound, inconclusive is not a pass, and the answer clause is timed with fillers excluded. |
| Missing answers and pairing undefined | Resolved. See the P3s below. |
| Web coverage had no stopping rule; tool evidence (Sol P1) | Resolved. There is a frozen reserve of 30, a named failure outcome, and only real handler execution counts. In `auto` with a chat-wire provider, search and fetch run as local handlers, so the script can observe this. |
| Leak check rejected literal brackets (Sol P2) | Resolved for a literal bracket after a well-formed tag. |
| §6 wording; agreement for prompts with no reply | Resolved. §6 matches §2 rule 3. |

§2, §3, §6 and `docs/emotion-labels.md` agree.

I simulated the delay gate by resampling the probe 2 paired differences, centred on zero and then shifted (300 trials per row, so rough):

| True added delay | Pass at 120 pairs | Pass at 240 pairs |
|---|---|---|
| 0 s | 93 % | 100 % |
| 0.1 s | 77 % | 95 % |
| 0.3 s | 3 % | 6 % |
| 0.4 s | 0 % | 0 % |

The gate can now both pass and reject at the sizes it claims to.

## Non-blocking

**[P2] Unused reserve prompts fall into the denominators as written**
- **Section:** §3 "Counting".
- **Claim:** "each frozen prompt is one entry in every denominator" and the reserve "is frozen with the set".
- **Analysis:** Read literally, an unused reserve prompt is a frozen prompt with no reply, so it scores as an invalid tag. With 30 unused out of 270, at most 89 % could be valid, below the 97 % bar. "Used in order" shows the intent, but the scorer should not have to infer it.
- **Evidence:** The two sentences in the same bullet.
- **Recommendation:** "Each prompt of the main set, and each reserve prompt actually run, is one entry."
- **Confidence:** High.

**[P3] When the delay interval is checked**
- **Section:** §3 "Delay".
- **Analysis:** "Add pairs up to 240" does not say whether to check after each added pair. Stopping at the first passing check raises the chance of a false pass.
- **Recommendation:** "Check at 120; if not passed, run to 240 and check once."
- **Confidence:** High.

**[P3] Small wording points**
- **Section:** §3 "Delay", "Character" and "Pass".
- **Analysis:**
  - "Same fresh history and memory state" could be read as empty history. It should mean the prompt's own earlier turns and memory notes, reset for each side.
  - A pair with an infinite difference has no second reply for the character comparison. Draw the 40 pairs from those with two replies.
  - "Bare bracketed label" is best defined as the §2 rule 3 shape.
- **Confidence:** Medium.

SIGN-OFF: APPROVED
