# M5-G5 C2a plan review R2 (Sonnet)

**Plan review, M5-G5 C2a, round 2, commit 4de26d3: one blocking finding.** All round 1 findings are closed, and every 1A.6 row comes out under the new rules.

### Findings

**[P2] 1A.4, gate rule (c): the gate lets in full commands, not only answers.**
- **Reason:** `is_settings_answer` also accepts any sentence of the exact grammar, and an exact command is applied with no yes. During the 10 s window a voice with an UNKNOWN verdict can therefore change a setting. Today that turn is dropped once an anchor is enrolled.
- **Case:** TARS asks "Did you mean humor 75 percent?". Someone else in the room, not confidently mismatched, says "set your sarcasm to 100 percent" or "be funnier". It passes rule (c) and is stored.
- **Proposed text:** "A sentence of the exact grammar that is admitted only by rule (c), without a speaker match and after an anchor was enrolled, is not applied: TARS asks 'Did you mean …?' and it counts as a question." The owner can still restate a command from far away. Change the "question open / Set your sarcasm to 60 percent" row to show both results: applied with MATCH, asked with UNKNOWN.
  - A relative command ("be funnier") needs a direction or amount question, like pattern E.
  - If you would rather accept this risk, say so in 1A.4. That is the owner's call, and it would close the finding.

**[P3] 1A.4: how answers are normalised is not stated.**
- "Okay" is a yes form, but `strip_openings` removes it.
- The recogniser may write "No. Fifty percent." instead of "no, 50 percent".
- **Proposed text:** "Answers and `is_settings_answer` compare after punctuation is removed and number words become digits, before any opening is stripped."

**[P3] 1A.4: "heard exactly, now or before" could be read too widely.**
- After an exact "humor", the answer "no, rumor" or "no, sartana" supplies a heard-as name.
- **Proposed text:** "Exactness belongs to the current name; a replacing name brings its own."

### What I checked
1. **Round 1 closure:**
   - **Gate and window:** the `settings-` question, rule (c), the 10 s and 18 s limits and the reducer rows address the dropped short answers.
   - **False questions:** whole-sentence patterns, the reminder and remember exclusions, and "your" or "you" in pattern D stop the ordinary, reminder and oven cases.
   - **Rows and answers:** the 11-word and sartana rows now pass. Yes to an incomplete question, name origin, numeric spans and both "turn up/down" orders are defined.
   - **Writing and test setup:** the write boundary, the revision rule and the test override that selects Parakeet are defined.
2. **Table:** I walked each 1A.6 row through the patterns, gate, record and answers by reading the text and code; none fails. Names must be matched before number words become digits, or "seven thousand" turns into "7 thousand". The text already requires that order.
3. **Unconfirmed heard-as name or number:** I found no path that stores one without a yes, apart from the wording point above. A yes from any voice that is not confidently mismatched does confirm it.
4. **Gate:** the `settings-` prefix cannot come from a model question, and the pending question is cleared on admission or abort. The mismatch, other-name and locked vetoes stay first. The one widening beyond answers is the P2.

I changed no files and made no network or robot calls. My attempt to run the parser and stop matcher failed because the local Python is 3.9, so nothing here rests on executed code.

SIGN-OFF: REJECTED — the widened gate admits a full exact command from an unverified voice and applies it without a yes.
