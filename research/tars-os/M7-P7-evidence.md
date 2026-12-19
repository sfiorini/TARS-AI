# M7 follow-up P7 — Web-tool availability reliability in `auto` mode (closure evidence)

Status: **CLOSED** — plan approved by gpt-6.3-astra plan review loop (R1 rejected, R2 approved
with 3 non-blocking notes folded), implementation reviewed 2/2 after R1 fixes, deployed
2026-12-19.
Commits: implementation `9ab460b` (on `9e4a1dd`); R1 fixes (tests/docs) `3a803ee`; plan locked in
repo `4063389`; STATE/docs closure this commit. Robot `tars`: `tars-core` active (boot_generation
`57-d480a83f…`), `tars-audio`/`tars-tts` active, `tars-servo` inactive/disabled (de-energised,
unchanged); doctor 8/10 expected (`pca9685`/`servo_unit` until M6 P6). Startup log now
`web mode: auto native_search_enabled=False direct_tools_enabled=True` (chat auto effective
capabilities).

## What was wrong
Chat `auto` first round offered only provider-native `{"type":"web_search"}` + client `web_fetch`
(no callable client `web_search`), and the policy note only warned about unavailability. Through
OmniRoute `auto-fast-free` the routed model sometimes answered "web tools unavailable/lacks active
connection" in plain text with zero client tool calls (live turns 429–434/437, 2026-12-19 23:15),
while news fetch worked. Fix: chat `auto` offers client function `web_search` + `web_fetch` from
round 1 (native chat search dropped in auto; explicit `native` preserved; anthropic/responses auto
unchanged); centralised `web_tool_capabilities()` drives payload/parser/loop/filler/diagnostics/key
gating; result-aware policy note; L31/L32/L34 updated.

## Reviews
- Plan review (astra): R1 REJECTED (root-cause/guarantee overstated, prompt false capability
  claims, D24 compatibility matrix/diagnostics, test migration inventory, incomplete-call
  invariant, live acceptance) → R2 APPROVED with 3 notes folded (test_web_tool_loop :372/:756
  migrations, native-vs-auto assertions + dedicated-key qualification, provenance only for
  successful recordable lookups). Ledger `review-plan-web-auto-tools.md`; D24 addendum 3.
- Implementation R1 (qwen4-max + astra medium): both REJECTED — P2 production Chat auto filler
  matrix/delay gap, P2 mixed-wire client-schema-rejection guard coverage lost, P3 L34 wording.
  Fix `3a803ee`: production-config chat auto slow tool-free zero-filler row; delayed 20 ms
  multi-call no-premature-filler then exactly one; schema rejection parameterized over
  chat/responses/anthropic asserting propagation, `_web_search_disabled is False`, one request;
  L34 + records fixed (conditional fail-loud; 2-attempt search/fetch budgets counting failed
  attempts). R2 both APPROVED at `3a803ee`. Ledgers `review-m7p7-r1-*`, `review-m7p7-r2-*`.

## Verification
- Laptop full **3,046 passed / 7 skipped**; Pi scratch **3,041 / 12 skipped**; focused 269;
  mypy strict 42; ruff clean both.
- Mutations 11/11 killed (9 initial + 2 R1): client search removal, native chat restore,
  diagnostics drift, note weakening, hidden filler re-enabled for chat auto, invocation callback
  bypass, Responses/Anthropic native auto break, cache/retry on schema rejection, threshold
  filler restore for production chat auto, function_schema_error guard bypass (Responses/
  Anthropic fail).
- Deploy: rsync with §5 excludes; `tars-core` restarted; startup log effective native=False
  direct=True; state IDLE normal; tars-servo inactive/disabled; doctor 8/10 expected.

## Live probes (deployed `3a803ee`, provider loop with core messages incl. policy note; fresh
provider per probe; TARS JSONL shows client `/v1/search` / `/v1/web/fetch` calls)
1. "search the web and give me the current time." → **2 client web_search calls** (firecrawl,
   queries current time UTC / exact UTC time and date) → provenance providers=1 queries=2 urls=10;
   answer honestly said it could not verify exact time from conflicting/placeholder search
   timestamps (tools were invoked; not "tools unavailable").
2. "Can you give me the current time in Central US?" → **2 client web_search calls** (Central US,
   Chicago) → provenance queries=2 urls=10; answer said live tool access limited for exact
   seconds but described CST correctly (model wording residual; tools invoked).
3. "What is the latest top US news headline today?" → **1 client web_search** (firecrawl, 5
   results: CNN/NBC/ABC/Reuters/WaPo) → fresh headline answer with bullets; provenance queries=1
   urls=5.
4. "Summarise https://example.com" → **1 client web_fetch** (firecrawl 200) → correct IANA
   placeholder summary; provenance fetches=1.
5. "You okay?" (conversational control) → no tool calls; normal TARS reply; provenance empty.
Total: 4/4 web probes invoked client tools from round 1 (5 searches + 1 fetch); control no tools.
No "web tools unavailable" plain-text refusal occurred in these probes. Model-dependent plain-text
no-tool refusal remains possible under tool_choice=auto (L34 residual); exact-current-time queries
may still be answered conservatively even after searches (search snippets lack live clock; fetch
could be used). End-to-end Core filler/provenance/spoken behavior is pinned by tests
(`test_chat_auto_delayed_multi_tool_invocation_fills_once_before_execution`, provenance tests,
hidden-native matrix) and was not re-run via voice here; optional owner voice check.

## Residuals (L31/L32/L34)
- Model may still answer in plain text without using offered tools; no refusal-text heuristic.
- Fail-loud only when tool-call intent has neither complete calls nor text; mixed partial/text
  not categorically rejected.
- Search and fetch each 2-attempt per-turn budget, counters advance before validation/execution
  (failed/malformed attempts count); max 3 tool rounds; model may word cap exhaustion poorly.
- Citations metadata depends on upstream (L34); explicit chat native hidden-search replay gap
  remains for `TARS_WEB_MODE=native` (L31); threshold filler only on explicit chat native /
  Responses native (L32).
