# M7 P2 R1 — qwen4-max: REJECTED (2 P2-ish: deepseek P2 + qwen4 P2; 3 P3)
qwen4 P2: Responses fallback discards done-only part text when any delta seen; repeated done doubles.
P3s: citation dedup unpinned (mutation survives); empty/system-only input [] no guard; EOF message wrong terminator for
Responses. Deepseek P2: completed payload status/error unread -> incomplete/failed success. Deepseek P3: annotation.added
event not captured; citation dedup unpinned; stale inventories (limitations L16, _HttpLlmStream docstring, EOF msg).
Verified 2530/7, test_llm 134, 19/19 red->green, 7 mutations killed.
