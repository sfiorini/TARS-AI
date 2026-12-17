# M7 P1 R1 — deepseek-v4.1-flash-1017 (max): REJECTED (2 P2 + 4 P3)
P2: finish_reason tool_calls + EOF without [DONE] now hard-fails turn (shared-parser regression); fail-soft retry/cache recognizes
only one refusal shape (in-band 200 error, marker past 300-char slice, strict-proxy tools.0 wordings bypass retry+cache -> repeated
un-degraded failures). P3: plan says TARS_LLM_WEB_SEARCH=0|1 but code refuses; max_uses=3 vs plan budget 1-2; startup refusal /
normalization / two markers / direct warning unpinned; tool_choice auto unprobed beyond live payload.
