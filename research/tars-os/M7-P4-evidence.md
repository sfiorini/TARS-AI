# M7 Web access P4 — spoken filler, web-turn timeout/citations/attribution (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m7-web-access.md` (P4). Implementer `codex/gpt-6-luna`. Base `866580b`.
Implementation `e3c19d9`, `7520f23`; R1 fixes `d02fb38`, `3667b05`, `3b9daae`; R2/R3 fixes
`0e74271`; docs closure `26e79d6`.

Features: web-enabled user turns get a bounded 40 s default THINK timeout (15–120 s via
`TARS_WEB_THINK_TIMEOUT_S`), a cached spoken filler (`[web].filler_phrases`, default
`Let me check.`, up to 8 normalized ≤120-char phrases, case-insensitive dedupe, empty disables)
played once per turn on client tool invocation (visible Anthropic `server_tool_use`; hidden
chat/Responses native search after 600 ms first-text threshold) and cancelled with the turn;
bounded redacted `web_turn_provenance` logs (provider/query/URL/fetch/citation counts, omit when
empty, cap 4000 chars, redact before truncation, URL credentials/query/fragment omitted, configured
LLM/web keys redacted); honest unavailable-answer system prompt (L34); fail-soft optional filler
config in TTS/Core (warning without refusal wording; Core still refuses when the secrets file is
required for LLM/provider config) (L35); native provider search-disabled state disables native
timeout/note/filler while `auto` retains client tools; non-web/internal/reminder/consolidation
turns unchanged.

Formal R1: qwen4-max APPROVED (4 P3); deepseek-v4.1-flash-1017 REJECTED (5 P3 incl. false-green
core filler fence test). R2 delta: qwen4-max APPROVED; deepseek REJECTED (P2 auto-retention
unpinned + 2 P3). R3 delta: both APPROVED, zero new defects, all 4 R2 mutations independently
killed by both reviewers, test counts matched. Verified: focused 748/2 skipped (10-file),
laptop 2716 passed / 7 skipped, Pi scratch 2719 passed / 4 skipped, mypy strict 35 files,
ruff clean. No live provider probe in P4 (P6 owns live verification).

Deployed 2026-12-17 (`0e74271`): code-only rsync to `~/TARS-OS` (no systemd unit changes),
restart `tars-tts tars-audio tars-core` all active, state IDLE normal, boot_generation
`52-e7d926e3f844463ab3019bb68b8d3eb0`, doctor 8/9 (only PCA9685 reset until M6 P4), core log:
`web mode: auto native_search_enabled=True direct_tools_enabled=True`. Defaults apply (no
`filler_phrases` / timeout override added). P5 configurable wake-ack phrases and P6 live
verification remain.
