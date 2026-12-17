# M7 P1 R1 — qwen4-max (xhigh): APPROVED (4 P3)
Verified 269 focused/2460-7 full, 16/16 red->green, 6/6 mutations, wiring audit. P3s: main() tests don't isolate new web env
vars; _is_web_tool_refusal accepts unsupported_feature without tool marker (over-broad 400); finish_reason tool_calls+EOF fails
turn (document limitation/P3 loop); plan design §1 still says TARS_LLM_WEB_SEARCH=0|1/secrets syntax vs shipped auto|on|off env.
