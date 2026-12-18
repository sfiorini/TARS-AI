# M7 P4 R1 — deepseek-v4.1-flash-1017: REJECTED (5 P3; one false-green)
P3 false-green: filler cancel fence test rejected by once-per-turn guard before _turn_is_active (mutation survives).
P3s: web_turn_provenance INFO on every web-enabled turn even empty; URL/text redaction duplicated core/llm; tts hard-fails
all speech on malformed filler/secrets config undocumented; filler cancel paths only CancelTTS pinned (PlayAck/FlushStream/
stale THINK timer need tests). Verified full 2702/7, mypy 34, ruff.
