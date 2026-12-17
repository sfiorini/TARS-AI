# M7 Web access P2 — OpenAI Responses provider (`openai-responses`) (CLOSED 2/2, deployed 2026-12-17)

Plan `docs/plans/2026-12-17-m7-web-access.md`. Implementer `codex/gpt-6-luna`. Base `a88e5ba`.
Implementation `027bbdc` (+ `92baef1` docs); R1 fixes `a5f31a1`, `f554fc8`, `28a96c8`, `30b6a0c`; R2 fixes `0e37781`.

Features: new selectable `TARS_LLM_PROVIDER=openai-responses` (same base_url/key/model precedence/D17 defaults;
`/responses` streaming payload with system→instructions + input user/assistant list, max_output_tokens, optional
temperature; empty/system-only input ValueError guard before request; existing providers unchanged). Native web tool
on normal user turns via `open_with_web_search`: `tools:[{"type":"web_search"}]` flat Responses shape, no web_fetch;
ordinary `open()`/internal/consolidation text-only. SSE Responses parser: `response.output_text.delta` text stream;
tolerates lifecycle/keepalive/annotation events; per-part identity coverage (item_id/output_index/content_index) with
done-only fallback, repeated/ambiguous/coarse-only disjoint fail-loud, ambiguous mixed parts fail closed; terminal
`response.completed` validates payload status (`incomplete` raises RuntimeError with reason, `failed`/cancelled raises
redacted LlmProviderError, unknown/null/non-string rejected, only absent/casefold `completed` success); incomplete/
failed/error events raise; clean EOF without terminator raises provider-neutral message naming response.completed;
no duplicate final text; `[DONE]` supported; abort/cancel preserved; citations bounded/redacted/deduped (16 cap) from
done/completed output annotations and `response.output_text.annotation.added` events; P1 web-refusal retry/cache
parity. Docs/limitations L16 inventories updated.

Formal R1: both REJECTED (deepseek P2 completed payload status/error ignored; qwen4 P2 done-only part dropped /
repeated done doubled; P3 citation dedupe, annotation.added, docs/EOF, empty input). R2: both APPROVED (new P3s:
coarse-only disjoint anonymous aliases duplicate/drop; omitted-order guard unpinned; unknown/non-string completed
status fails open). R3: both APPROVED (no new defects; 10 focused vs 7 fail/3 pass base, 4/4 mutations killed).
Verified merged: laptop 2552 passed / 7 skipped, Pi 2555 passed / 4 skipped, test_llm 156, Responses sel 41, mypy
strict 33 files, ruff clean. Deployed 2026-12-17 (`0e37781`): tars-core active/NRestarts=0, `llm provider:
openai-compatible` default unchanged + web mode auto native enabled, state IDLE normal boot_generation 49-…, doctor
8/9 (PCA9685 until M6 P4). Live provider probe on robot: `OpenAiResponsesProvider.open_with_web_search` returned
fresh NASA headline + source URL (217 chars). P3 (direct OmniRoute APIs + key/discovery/tool loop) next.
