# M7 Web access P1 — native provider web_search on openai-compatible chat + anthropic messages (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m7-web-access.md`. Implementer `codex/gpt-6-luna`. Base `d1e1147`.
Implementation `c80993f`; R1 fixes `8c9cbbb`, `bd7dbe1`; R2 fixes `ca33da2`, `4de8019`.
Config: `TARS_WEB_MODE=off|native|direct|auto` (env only, validated, default `auto`; `direct` warns/disabled until P3);
`TARS_LLM_WEB_SEARCH=auto|on|off` cap; web tools only normal user turns via `open_with_web_search`; consolidation/internal
use text-only `open()`; no reducer/World/REPLAY_VERSION change.

Features: OpenAI-compatible chat adds `tools:[{"type":"web_search"}], tool_choice:"auto"` (live-probed 2026-12-17 200
streaming); Anthropic Messages adds `tools:[{"type":"web_search_20250305","name":"web_search","max_uses":2}]`; SSE parsers
tolerate role-only/keepalive/tool_calls deltas, server_tool_use/input_json_delta/web_search_tool_result/citations/non-text
blocks; `finish_reason:"tool_calls"` recorded allowing continuation and clean EOF without `[DONE]` (true no-terminator EOF
still raises); fail-soft structural refusal classification (`LlmProviderError` status 200/400 + error type/code + tool
markers incl. strict-proxy/underscore tokenized/mirrored in-band 200 text) → one logged redacted retry without tools before
any text, provider-instance web disable cache, cache-disable on web-attributed residual failure; auth/quota/422/generic 400/
after-text no retry; redact-before-slice both in-band parsers; startup invalid env refusal JSONL-pinned; direct warning pinned;
test hermeticity env isolation; docs/plan P1 semantics/evidence.

Formal R1: qwen4-max APPROVED (4 P3); deepseek-1017 REJECTED (2 P2 + 4 P3). R2: qwen4 APPROVED; deepseek REJECTED
(P2 partial in-band 200 + redact order + tool-named type/code). R3: both APPROVED (no new defects). Verified merged:
laptop 2506 passed / 7 skipped, Pi 2509 passed / 4 skipped, focused 384, mypy strict 33, ruff clean; mutations
(tool payload/refusal classification/in-band/tool_calls marker/env normalization/startup/redaction order/underscore 20).

Deployed 2026-12-17 (`4de8019`): tars-core active/NRestarts=0, logs `llm provider: openai-compatible`, `web mode: auto
native_search_enabled=True`, memory wired, state IDLE normal boot_generation 48-…, doctor 8/9 (PCA9685 until M6 P4).
Live provider probe on robot: `OpenAiCompatibleProvider.open_with_web_search` returned fresh NASA headline + source URL
(217 chars). No schema migration.
