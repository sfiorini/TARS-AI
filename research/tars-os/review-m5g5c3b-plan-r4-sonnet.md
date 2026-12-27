# M5-G5 C3b plan review R4 (Sonnet)

**Review of plan §3B, round 4 (fixes only), commit `1da015d`: no P0 to P2, one P3.**

**[P3] Line 532: the blocked-like reply asks for words that may not work**
- **Reason:** The reply ends "Tell me to forget that first." The obvious answer is "Forget that." By (c) (line 543) that looks only at facts from the previous turn. That turn is the blocked remember request, which wrote nothing, so the sentence goes to the model.
- **Concrete case:** The remembered dislike of tea is active. "Remember that my likes is tea" gets the fixed reply, then "Forget that." reaches the model. Nothing changes, so it is safe, but the owner followed the instruction and got nowhere.
- **Proposed text:** "You told me to remember that you don't like tea. To change that, first say: forget that I don't like tea."

**Round 3 status**

| Round 3 point | Status |
|---|---|
| Both P2: "Forget that" after a confirmed rename | Closed: the row is split (lines 568–569), and line 543 says an answer is a turn like any other. |
| Sol P2: remembered dislike against an equal automatic one | Closed: line 531 and the new row at line 577 agree. |
| Sol P2 and Sonnet P3: clean-up after a grouped yes | Closed: line 546 covers every ended fact's source turn, answer and session, and line 591 tests it. |
| Sonnet P3: no reply for a blocked like | Closed, apart from the wording above. |
| Sol P3: "you prefer" | Closed: line 544 names `preference`. |

**Checked**
- **Text:** the diff from `fc0082d`, all of §3B and its table, the parts of §1B.4 and §3A it relies on, and both round 3 reports.
- **Code at `9725bdf`:** the guardrail, remember and statement parsing, `extract_explicit`, the consolidation duplicate and newer-fact checks, and fact insert and supersede.
- **Silent changes:** the one new ending without a question replaces an automatic dislike with an equal remembered one, so what TARS knows stays the same.
- **Forgotten facts:** forgetting that remembered dislike does not clean up the turn behind the replaced automatic row. The reply already says that other things said may still come up, and the read mark stops the fact being saved again.
- **Ordinary sentences and cuts:** the changes start no new question, and I found nothing worth cutting.

This was read-only: I ran no tests and changed nothing.

SIGN-OFF: APPROVED — the round 3 points are closed without a new contradiction; only one P3 on reply wording remains.
