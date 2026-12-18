# M7 Web access P3b — client tool-call loop (`web_search`/`web_fetch`) + full mode wiring (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m7-web-access.md` (P3 split P3a/P3b). Implementer `codex/gpt-6-luna`. Base `0387681`.
Implementation `095f394`; R1 fixes `db2fa53`, `fc6abd4`, `5c14dc6`; R2 fixes `ec292d3`, `6bfd3ba`; R3 fixes `9eab874`, `caad827`.

Features: full mode wiring — `off` none; `native` P1/P2 only (no client tools, no web key); `direct` client tool loop
`web_search`+`web_fetch` (no native server tool); `auto` default native `web_search` + client `web_fetch` mixed on normal
user turns (live-probed all 3 wires; model invoked web_fetch), native refusal falls back once to direct loop; auto/direct
require separate `[web].api_key` (never inherited; explicit equal allowed; clear startup refusal; native/off exempt);
internal/consolidation text-only. Client tool loop all three providers: function tool schemas `web_search`/`web_fetch`
validated args/domains/URL (`validate_fetch_url` + optional `[web] fetch_allow_domains`/`fetch_deny_domains` env
TARS_WEB_FETCH_ALLOW_DOMAINS/TARS_WEB_FETCH_DENY_DOMAINS IDNA/suffix-safe deny-wins empty-permissive), untrusted-content
wrapping/size caps; chat streaming tool_calls accumulation (split/repeated names, native index-only markers tolerated,
unknown complete calls → `Tool error: unknown web tool.` retry, dangling finish guard); Responses function_call items/
arguments deltas/completed, reasoning/message/web_search_call replay, done-item missing args preserves streamed args;
Anthropic tool_use/input_json_delta/thinking/signature reconstruction, server_tool_use/web_search_tool_result/text/tool_use
replay, unknown complete calls routed, dangling intent guard; max rounds 3 / searches 2 / fetches 2; abort/cancel fences,
stale results dropped, bounded redacted errors; citations/provenance bounded; L31 chat hidden-native residual documented;
L28/L29 now ship configured fetch allow/deny controls with OmniRoute-side DNS/redirect residual; deployment/STATE web-key
prerequisite documented; plan evidence baselines corrected (19/3 at 0387681, 8/21 at 095f394, 4/29 at 5c14dc6, loop 37 tip).

Formal R1: both REJECTED (auto chat native marker failure; multi-round replay drops native context; L28/L29 gate flip;
split-name/schema-400/refusal-cache false-green/args clobber/baseline/web-key notes). R2: qwen4 APPROVED; deepseek REJECTED
(new P2 chat unknown calls empty reply; Anthropic thinking; generic refusal fallback). R3: qwen4 APPROVED; deepseek REJECTED
(new P2 Anthropic/Responses unknown calls empty reply; STATE label/scratch). R4: both APPROVED (no new defects; cross-wire
shared rule + guard verified 4 red/33 pass → 37 green, 5/5 mutations; scratch cleaned). Verified merged: laptop 2677 passed /
7 skipped, Pi 2680 passed / 4 skipped, loop 37, focused 555, mypy strict 34 files, ruff clean.

Deployed 2026-12-17 (`caad827`): backup secrets; added separate `[web].api_key` (same value as LLM key, set explicitly,
file 0600) to /etc/tars/secrets.toml; tars-core active/NRestarts=0, logs `web mode: auto native_search_enabled=True
direct_tools_enabled=True`, memory wired, state IDLE normal boot_generation 51-…, doctor 8/9 (PCA9685 until M6 P4).
Live auto probe on robot: `open_with_web_tools` fetched https://example.com via client web_fetch loop and returned grounded
one-sentence answer (155 chars). P4 filler, P5 wake-ack phrases, P6 live verification remain.

## Owner live confirmation (2026-12-17)
Owner tested web search in live robot conversations after P3b deploy: "the web search … seems to work great" and
"so far the robot conversations are way better than the original TARS-AI code." Confirms P1–P3b live end-to-end
(voice → LLM web tools → search/fetch → spoken answer) from the owner's side.
