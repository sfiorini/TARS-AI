# M7 P3b R1 — qwen4-max: REJECTED (2 P2 + 4 P3)
P2: auto chat loop fails turn on P1-tolerated intermediate native tool_calls marker (index-only/no id/name collected+stop+RuntimeError, not refusal); multi-round auto replay drops native search results/intermediate text (Anthropic server_tool_use/web_search_tool_result/text; Responses message/web_search_call/reasoning).
P3: refusal-cache test anthropic arm false-GREEN (checks type != web_search not web_search_20250305); Responses record() clobbers streamed args when done/completed item omits arguments; Responses reasoning items not replayed/no store semantics (limitation).
Verified 527 focused/2649-7 full, 19/22 red baseline, 5 mutations, mode matrix/URL/arg/untrusted/abort/key checks.
