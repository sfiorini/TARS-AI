# A7 plan review R2 (Sonnet)

**Reviewer 1: A7 round 2 (fixes, `3f6b7a9..main` at `088dda6`)**

All the R1 findings are resolved. I found no P0, P1 or P2, only two P3 notes.

**R1 findings**
- **Echoed reminder:** resolved. The new reminder is 37 characters, inside the 40-character window. I ran it through the `03a274d` filter at every chunk size, with `expect_tag` both on and off. Whole echoes were removed, and so was one cut off at 20 characters at the end of the text.
- **Reminder reaching a web search:** resolved for the client `web_search` tool. The limit for a provider's built-in search is stated.
- **Fallback model untested:** resolved. A pass now qualifies the observed mix, "must work on both" is withdrawn, and a model with fewer than 30 replies is listed as not qualified.
- **Model name source, frozen list, echo check, causal claims:** resolved.

**Numbers:** my recount of `out8` to `out12` matches the new §7 table, including the 30 failed or timed-out calls in probe 11. §2, §3 and §7 agree.

**Findings**
- **[P3] §3, client `web_search` handler:** "passes the model's `query` through `strip_tone_tags` before it validates" breaks if followed literally.
  - The model can send a missing or non-string `query`.
  - `strip_tone_tags(5)` raises `TypeError`, which the handler's `except` list around `_run_search` (`main:src/tarsos/llm.py`) does not catch. Today the same input returns a "Tool error".
  - Fix: add "when it is a string".
- **[P3] §3, pass list:** "no `hidden tone tag` in any … search query" can only be checked for client-tool queries. §3 already says core cannot see built-in search queries, so say "any search query the client tool receives". Otherwise the evidence could read as covering both.

SIGN-OFF: APPROVED
