# Code review A10 R1 (Sonnet)

**Round 1 review of `4e128561819d4a6b816e16203a63528d148464a0` (`claude/m5-g3-a10-tone-text`) against `1598e7eaa5a53981c2cbff6e0ba907c929ef3274`**

No findings at P0 to P3.

- **Text:** `TONE_TAG_INSTRUCTION` equals the A10 text in the plan character for character (699 characters, ASCII).
- **Disabled tone:** `DISABLED_TONES` is `{"excited"}`, and its comment (one agreed reply in attempt 1) matches the plan.
- **Scope:** only `src/tarsos/emotion.py`, `tests/test_emotion.py` and `docs/deployment.md` changed.
- **Docs:** the changes in `docs/deployment.md` agree with the code and the plan.

**Tests:** `tests/test_emotion.py` passes on the exported commit (247 passed). I did not run the full suite. These mutations were each caught:

| Mutation | Caught by |
|---|---|
| Empty the disabled set, or add `sad` to it | the default-set test |
| Change one word or the final punctuation of the instruction | the exact-text test |
| Apply the disabled set before the word rules | the four word-rule cases on an `excited` reply |
| Stop disabling `excited` in selection | the first-clause default test |
| Let the label win over the uncertainty and thanks rules | the two "outranks" tests, now using `sad` |
| Change the `excited` mapping | the row test, with the set patched to empty |
| Remove `excited` from the filter's known labels | the new filter rows |

One other mutation, a fallback gesture after the label lookup, survived. It changes no behaviour, because every label that reaches the lookup is in the map.

**Other tests:** I found no test elsewhere that now passes for the wrong reason. A search of the commit showed `select_talk_sequence` is called only from `core.py`, and the wiring tests do not use `excited`.

SIGN-OFF: APPROVED — the change matches the locked A10 text and scope, the required tests exist and fail on their faults, and the docs are accurate.
