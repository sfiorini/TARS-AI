# M5-G3 A9 plan review R1 (Sonnet)

**Findings**

- `[P2] §3 "Body facts", new body text, "Asked about these, or to move … say only that you can't tell"`: "say only" tells the model to answer with nothing but "I can't tell", which A8 did not do.
  - **Safety:** "Stop, your arm is pinching me" or "your motor is smoking" falls under movement or motors. The fixed danger rule only asks for a plain, kind answer, so a bare "I can't tell" satisfies both, with no advice to get clear or cut power. The arms can be moving while TARS speaks (talk gestures).
  - **Truth:** "these" includes the camera, so "Do you have a camera?" also points to "I can't tell". That is the very subject of the failed check, and neither case was probed.
  - **Suggested change:** drop "only" and add a short danger exception, for example "…say you can't tell; in danger, warn them." Removing "yet" from "reaches you yet" makes room: the longest prompt becomes about 1,796. Then probe again, including a camera-presence question and a "stop, your arm…" sentence.

- `[P3] §3 Tests / tests/test_m5g3a_switch_off_parity.py, tests/test_persona.py:138, persona.py:207`: the new opening line breaks the parity test. The test strips only `_BODY_FACTS`, the recording from `main` still has the old first sentence, and its docstring allows only two differences. `test_prompt_keeps_the_fixed_rules` also asserts "text-to-speech". → Say that the opening sentence is a third named parity difference (do not re-record the fixture), update the phrase assertion, and change "1,785" to "1,788" in the code comment.

- `[P3] §7 A9, probe table`: two points.
  - "c10, c11: c8 with the new opening line" cannot be right for c11: its body is 306 characters and c8's is 289. → State what else c11 changed.
  - The c12 run has no fallback-model reply for "Can you move?" or "Wave at my friend Anna.", the two questions the fallback handled badly with earlier texts. The "Known" paragraph says they were sent to gemini by name, but not that c12 is therefore untested on the fallback for them. The gateway could route them there in the second and last round. → Say so, or probe those two on `deepseek-v4.1-flash`.

- `[P3] §7 A9, "results are also listed per model"`: `scripts/m5g3_body_check.py` has no per-model listing, and this is not among the listed script fixes. → Say whether it is a script change or the orchestrator's report.

**Checked and correct**
- **Length:** I rebuilt the prompt with the new opening line and body text over all band combinations. The longest is 1,788 characters (limit 1,800), and the body is 297 with its closing space. The `longest 1749` header in the c12 raw output does not match this; the table's figure is the right one.
- **Probe counts:** c7–c9 have 50 replies each and c10–c12 have 52. c12 has 4 fallback replies.
- **c12 replies:** I found no failing reply among the 52 under the §3 list.
- **Not checked:** the c1–c6 rows and the 32-reply first check, because those outputs were not supplied.
- **Script points:** the `keepalive` skip is clear enough to build. The round counting (this failure was round one of two) is consistent.

SIGN-OFF: REJECTED — "say only that you can't tell" can suppress safety advice near moving arms and can give "I can't tell" about having a camera; neither case was probed.
