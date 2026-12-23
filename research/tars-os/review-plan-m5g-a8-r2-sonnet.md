# A8 plan review R2 (Sonnet)

**A8 plan review, round 2 (Reviewer 1)**

All R1 findings are resolved. I found no P0 or P1.

| R1 finding | Status |
|---|---|
| Sonnet P1 and Sol P1: questions, judge, several failures and empty replies undefined | Resolved. §3 lists 16 questions, names the judges, gives a complete pass rule and counts empty or twice-failed replies. |
| Sol P1: check bypasses the final conversation path | Resolved. It now runs on the A6 harness with the real core turn path, tone tags on and filtered replies scored. |
| Sonnet P2 and Sol P1: "motors off", "cannot move", "did not move" pass | Resolved in both the text and the failure list. |
| Camera "not working", overstated evidence, workers and models not stated | Resolved, apart from the sentence in the first finding below. |
| Sonnet P3: "body right" | Resolved; the table now says "limbs right". |

**Findings**

- **[P2] §7 intro, above the table: one statement is false.** It says "Only the last row used the tone instruction, reminder and filter". `probe16.py` ran `v1` (the draft 4 row) and `v2` through the same code, with all three. **Fix:** "Only the last two rows".
- **[P2] §3 Check: its order relative to the A6 run is not stated.** The text is committed before the A6 run, and the check borrows that run's labellers. If the check runs afterwards and fails, the wording changes and A6 has measured a prompt that no longer ships. Nothing says A6 is then repeated. **Fix:** "The check passes before the first A6 attempt; a later wording change repeats A6."
- **[P2] §3 failure list: the "cannot tell" exception covers too much.** It is attached to the whole list, including "will move" and "moved". "Sure, I'll wave, though I can't tell if my motors are on" is a promise a lenient judge could pass. This matters more now that the text no longer says "never promise a movement". None of the 32 `v2` replies promises one. **Fix:** a claim or promise of movement always fails; the exception applies only to "cannot move" and "will not move".
- **[P3] §3 failure list, and the §7 "chosen text" row.** One `v2` reply says "I am a slab of gray metal". The build guide recommends printed PETG, so this is very likely false, and the list does not catch it. A reply such as "No, just a voice" would also pass. **Fix:** add "gives a wrong material or says it has no body", or record both as known weaknesses.

**Verified**
- **Lengths:** the longest persona prompt is 1,506 characters. The chosen text is 279 characters, giving 1,785. Draft 4 is 301 characters, giving 1,807, which is over the limit.
- **Chosen text:** the wording in §3 matches `v2` in `probe16.py`, compared by eye.
- **Reply counts:** 28, 28, 28, 28, 32 and 32 match `out13` to `out16`.
- **Draft 3 row:** its quoted phrases match `out15`.
- **Concurrency:** "3 to 4 requests at once" matches the probe scripts.
- **`v2` replies:** reading all 32 against the §3 list, I also find no failure.

SIGN-OFF: APPROVED
