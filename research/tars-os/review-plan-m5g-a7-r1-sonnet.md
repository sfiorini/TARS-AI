# A7 plan review R1 (Sonnet)

**Reviewer 1: amendment A7 (`7e2ae09..3f6b7a9`)**

**Numbers.** I recounted the raw files and every table row matches:

| Probe | Result |
|---|---|
| 4 | 32/32 single, 62/64 conversation |
| 5 | 108/128, and 102/128 with the other wording |
| 6 | 50/64, 63/64, 64/64 |
| 7 | 93/96 (two errors, one missing tag), 95/96 (one error) |
| 8 | Gemini 32/32, DeepSeek 44/64 |

The 960 total, five advertisements and one garbage burst also hold, going by a pattern search. The instruction used by the probes is identical to the one at `03a274d`.

**Grammar.** All four clarifications match the code: the 40 characters include `[`, only `\n` and `\r` break lines, rule 3 is ASCII, and blanks after a removed word are dropped.

**Request paths.** The stated insertion point covers all three open paths, including the tool loop and the web-search fallback, which reuse the same message list. History, memory, matching and the live view use `transcript`, not the request copy.

## Findings

**[P1] §7 last paragraph and §3 "Route (A7)": the run does not ensure the fallback model is tested**
- §7 says "TARS must work on both" and "the §3 acceptance run covers both".
- §3 runs turns one at a time. §7 itself says parallel requests probably triggered the fallback, so the run may get few or no DeepSeek replies.
- There is no minimum count per model, and the pass rules apply to all replies together. Per-model results are only reported.
- **Failure:** the run can pass on Gemini alone. If DeepSeek answers 10% of replies, it can miss about 30% of its tags and still meet the 97% overall rule.
- The reminder has also never been shown to work on DeepSeek. Probe 8, the only probe that names the model, had no reminder.
- **Fix:** add a supplementary arm pinned to the fallback model, for example at least 64 conversation replies with at least 95% valid tags. The other option is to say plainly that the fallback is neither shown nor gated, have the owner accept that, and delete "covers both".

**[P2] §2 and §3 "Reminder": the stub provider echoes the reminder**
- `StubLlmStream` replies with the last user message (`llm.py`, around line 2526).
- **Failure:** with `TARS_TONE_TAGS=1` and the stub, the filter removes only `[tone:...]`. The reply "You said: hi (Start with the hidden tag.)." is then spoken, shown, and stored in history and memory.
- It also breaks the required test that the next turn's history does not contain the reminder, if that test uses the stub.
- **Fix:** skip the reminder for the stub, or have the stub strip it.

**[P2] §3 "Prompts": the reminder is not in the frozen list**
"Filter, instruction, script and definitions are committed first" leaves out `TONE_TAG_REMINDER`. Its wording could then change between a trial and the scored run. Add it to the list.

**[P3] §3: the echo check is outside "Pass, all required"**
"No reply may contain `(Start with the hidden`" sits under "Route". Move it into the pass list. The search text is good, because it survives the filter. Also check the recorded web search queries for it. The model writes those from a request that now contains the reminder, and §3's "web queries keep the user's own words" promise does not mention them.

**[P3] §3 "Route": recording the model name needs a stated method**
`llm.py` never reads `model` from the response. Say that the script captures it with a wrapping transport, so no `src` change is implied.

**[P3] §7: limits not stated**
- Every reminder probe used conversations with 4, 5 or 9 earlier turns, never a first turn.
- The probes measured only whether a tag was present, not whether its label was right or the character changed. The §3 run does cover those two.

SIGN-OFF: REJECTED — the amendment requires the tag to work on both route models and says the acceptance run covers both, but one-at-a-time turns with no per-model minimum can pass without testing the fallback at all.
