# M5-G plan amendment A6 review R2 — Reviewer 1 (Sonnet)

# A6 plan review, Reviewer 1, round 2

I did this read-only. I checked the diff `4d0d674..main` against the source at `main`, and reran `rep2.py` and `rep3.py`. Their figures match the §7 table.

## Blocking

**[P1] The delay gate cannot be evaluated on the path the acceptance run uses**
- **Section:** §3 "Delay" and "live acceptance".
- **Claim:** The run uses the real core with the production provider and web mode. The gate is "from the first raw text to the first speakable text on the streaming path, median ≤100 ms, p95 ≤300 ms".
- **Analysis:**
  - With `openai-compatible` and web mode `auto` (the default), the run has no streaming path. Chat `auto` uses client tools, and `_WebToolLoopStream` collects the whole round before yielding any of it.
  - Measured at the filter, the delay is therefore about zero whatever the tag costs, so the gate cannot fail.
  - If "streaming path" means a separate plain `provider.open` run, the plan does not define it: no prompts, count or web mode.
  - This also replaces the earlier paired ≤150 ms gate. Nothing now bounds what the instruction or tag adds to time to first speech, and the plan does not say so.
- **Evidence:** `llm.py` `web_tool_capabilities` (`wire == "chat"` gives client tools) and `_WebToolLoopStream._iterate` (`text_chunks` are yielded only after the round ends). `DEFAULT_WEB_MODE` is recorded as `auto` in `STATE.md`.
- **Recommendation:** Either:
  - define a separate streaming measurement (`TARS_WEB_MODE=off`, a stated number of replies, first raw to first speakable text); or
  - drop this gate, and state that the deployed path buffers and that added latency is not gated.
- **Confidence:** High.

## Non-blocking

**[P2] `filtered_stream` does not say it closes its source**
- **Section:** §2 `filtered_stream`; §3 wiring.
- **Analysis:** The deadline wrapper calls `aclose()` on `source_iter`, which would now be the filtered generator. Closing an async generator that is inside `async for` does not close the inner iterator. This would lose core's deterministic close of the provider iterator on cancel or barge-out.
- **Recommendation:** Require `filtered_stream` to `aclose()` its source in `finally`, and test it.
- **Confidence:** High.

**[P2] "Valid tag" has two readings**
- **Section:** §2 rules 1 and 3; §3 "valid leading tag ≥97 %".
- **Analysis:**
  - §2 says `label` is neutral unless the reply starts with "a valid tag", but rule 3 also lets a bare `[amused]` set it. The scorer could count that as valid or invalid, which changes the pass result.
  - "Any letter case" is stated for `[tone:` only, so `[tone:Happy]` is undefined.
- **Recommendation:** Say that only `[tone:<known label>]` counts for the gate, and whether the label is case-insensitive.
- **Confidence:** High.

**[P3] Truncated tag in `strip_tone_tags`**
- For a string ending in `[tone:ha`, `finish()` drops the held text. `strip_tone_tags` applies only rules 1, 2 and 4, so it would leave `ha` or the whole fragment, depending on how rule 2 is read at end of string.
- **Recommendation:** State the output and add it to the test table.

## Round 1 findings

| Finding | Status |
|---|---|
| Latency evidence | Resolved in §7. The replacement gate has the P1 above. |
| Filter contract | Resolved, apart from the two small points above. |
| Gate passing without proven emotions | Resolved: minimum proven emotions, agreement floor, counting rules and `DISABLED_TONES`. |
| Deployed path | Resolved, except for delay (P1). |
| Tool continuation and error text | Resolved: accepted within one turn and stated; failure text is stripped. |
| `finish()` and filler timer | Resolved, apart from the close (P2). |
| Label definitions, placement, question rule | Resolved. |
| Character drift and memory context | Resolved. |

§2, §6 and `docs/emotion-labels.md` agree on the seven tones, reply-level labelling and `DISABLED_TONES`.

SIGN-OFF: REJECTED — the new delay gate is undefined or unable to fail on the deployed web-mode path, which buffers each round before the filter sees it.
