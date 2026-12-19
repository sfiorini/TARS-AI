# M7 follow-up (P7): Web-tool availability reliability in `auto` mode

Status: **LOCKED 2026-12-19 after gpt-6.3-astra (medium) plan review R2 APPROVED — not yet implemented.**
Owner directive (2026-12-19): plan must be reviewed by Astra in a loop until approved; then the
usual implementation drill (implementer + two blind reviewers 2/2, deploy, evidence). Keep the
robot's current state unchanged (`tars-servo` stopped/disabled; no hardware).

## 1. Symptom and evidence (2026-12-19 23:15–23:19 CST, robot `tars`, deployed `12d45b3`)
Owner asked TARS for the current time / "search the web"; TARS replied "web lookup is
unavailable right now", "web search is unavailable", "my current operational configuration
lacks an active connection to web search tools." Other requests (news fetch) worked in the
same session.

- Core startup: `web mode: auto native_search_enabled=True direct_tools_enabled=True`;
  `direct OmniRoute web tools enabled for user turns`; `[web].api_key` present; providers
  healthy (`GET /v1/search` 200, firecrawl results=5).
- Failing turns (memory rows 429–434, 437): core JSONL shows **one** `POST /v1/chat/completions
  200` per turn and **zero** `/v1/search` or `/v1/web/fetch` requests from TARS (this does not by
  itself prove no hidden server-side execution inside OmniRoute; see §2 confidence).
- Working turns in the same minutes: turn 9 called client `web_fetch` (worldtimeapi) then client
  `web_search` (firecrawl, 5 results); turn 435 (news) fetched `news.google.com/rss` and
  answered fresh headlines. Direct probe likewise called client tools.
- Offline probes (`TARS_SECRETS_FILE=/etc/tars/secrets.toml`, `open_with_web_tools`):
  - `auto`: first chat completion → client `web_fetch` (time.is) → client `web_search` allowed
    only after that client round → two searches → final chat completion raised `RuntimeError:
    llm provider returned an incomplete tool call` (no final text).
  - `direct`: first round client `web_search` + `web_fetch` → 2 searches → final text said
    "search capability has reached its limit" (`MAX_WEB_SEARCH_CALLS=2` hit).
  - Raw OmniRoute `POST /v1/chat/completions` with `tools=[{"type":"web_search"}, function
    web_search, function web_fetch]` returned 200 and the routed model (`gemini-3.5-flash-lite`)
    emitted a **client function `web_search`** tool call.
  - A direct-mode probe with the same two client function tools succeeded for a news query
    (search + answer) without native tools.

## 2. Root cause — confirmed defect vs inferred behaviour (revised)
**Confirmed payload defect:** on the OpenAI-compatible chat wire, `auto` first round offers
provider-native `{"type":"web_search"}` plus client function **`web_fetch` only**
(`_mode_tools`: `include_search=not native_search`). No callable client `web_search` function is
offered until after a client tool round starts. In the failing turns the model produced plain
text with no tool call; a client-only auto/direct payload gives the model a callable search
function from round 1.

**Inferred model behaviour (not deterministic):** the routed free model may still answer in
plain text without invoking an available tool (`tool_choice="auto"` at `llm.py:1942`; the loop
yields ordinary text when no calls are collected, `llm.py:959`). Offering a callable function
guarantees *availability in the request payload*, not *invocation*. Zero TARS-side direct API
calls cannot prove no hidden native execution occurred inside OmniRoute.

**Prompt contributor:** `WEB_UNAVAILABLE_SYSTEM_NOTE` only describes the failure case ("if web
lookup is unavailable or a tool reports an error, say that you could not verify it live…") and
never says the request carries web tools that should be tried first. The model can therefore
produce a false "web tools unavailable" refusal instead of calling tools.

**Deterministic guarantee of this fix:** every web-enabled user turn on the default chat `auto`
path carries callable client `web_search` + `web_fetch` functions in round 1, with a
result-aware policy note; the tool loop executes complete calls, applies caps/guards/provenance,
and passes plain-text no-call answers through unchanged (no refusal-text heuristic). A plain-text
false-unavailability answer remains model-dependent and is recorded as a residual (L34) with a
simulated case documenting the behaviour.

## 3. Goals / non-goals
**Goals**
- Default `auto` on OpenAI-compatible chat offers client `web_search` + `web_fetch` from round 1
  (native chat `web_search` no longer offered in `auto`; explicit `native` remains the
  compatibility path).
- Capability-conditional, result-aware policy note (see §4.2) that does not claim a tool exists
  when it was not offered, does not instruct "say unavailable" on every tool error, and handles
  partial success / cap-limit errors correctly.
- Centralised effective-capability selection so payload, parser, refusal fallback, hidden-native
  filler logic, and startup diagnostics agree for every provider/mode/capability combination.
- Preserve caps (3 rounds, 2 searches, 2 fetches), argument/URL guards, untrusted-content
  wrapping, provenance, filler hook before execution, cancellation fences, direct/native/off
  behaviours on other wires, dedicated `[web]` key requirement, and no config change for default
  use (no provider/key changes).
- Migration of existing regression/mutation coverage to the new Chat `auto` contract.

**Non-goals**
- No refusal-text heuristics / automatic retry on plain-text "unavailable" answers.
- No change to caps or incomplete-tool-call fail-loud handling in this package (see §4.3).
- No change to native `auto` behaviour on `anthropic` / `openai-responses`, or to explicit
  Chat `native` mode (its native refusal fallback stays).
- No change to direct `web_search`/`web_fetch` clients, SSRF/fetch host policy, provider
  discovery/priority.
- No hardware/motion changes; robot `tars-servo` stays stopped/disabled during deploy.

## 4. Design
### 4.1 Effective capability matrix (D24 amendment — explicit owner decision requested)
Proposed **D24 amendment** (to be recorded in DECISIONS/STATE when plan is locked):
default `TARS_WEB_MODE=auto` remains, but on the **OpenAI-compatible chat** wire `auto` means
**client function tools `web_search` + `web_fetch` from round 1** (no provider-native chat
`web_search` offered). Rationale: native chat server-side search is hidden (L31), not reliably
invoked/exposed through OmniRoute free routes, and a callable client search from round 1 is the
tested path. Explicit Chat `native` preserves native server-side search as the compatibility
option; `anthropic`/`openai-responses` `auto` keep native `web_search` + client `web_fetch` +
native-refusal fallback.

Effective matrix (`TARS_LLM_WEB_SEARCH` capability gate applies to both native and direct tool
availability; `off` disables all web tools on user turns; `auto`/`on` behave identically as the
capability-enabled default — no new meaning for `on`):

| Wire / mode | off | native | direct | auto |
|---|---|---|---|---|
| openai-compatible chat | none | native `web_search` only (+ refusal fallback) | client `web_search` + `web_fetch` | client `web_search` + `web_fetch` (native chat search NOT offered; `native_web_search_enabled(chat, auto)=False`) |
| openai-responses | none | native `web_search` (+ refusal fallback) | client `web_search` + `web_fetch` | native `web_search` + client `web_fetch` + refusal fallback |
| anthropic | none | native `web_search_20250305` (+ refusal fallback) | client `web_search` + `web_fetch` | native `web_search_20250305` + client `web_fetch` + refusal fallback |

- Startup diagnostics `web mode: … native_search_enabled=… direct_tools_enabled=…` must report
  the effective values for the selected provider (chat auto: native=False, direct=True).
- `[web]` dedicated-key requirement unchanged for direct tools: applies whenever direct web
  tools are effectively enabled by the mode/provider matrix (auto/direct with capability not
  `off`); native/off and capability-off configurations do not require it.
- Tool selection is centralised in one helper used by: `_mode_tools`/payload, parser
  `client_names`, `_WebToolLoopStream` `native_search`/`client_tools` initial values, core
  `native_web_search_enabled`/`hidden_native_search`, filler decision, and startup logs.
- Explicit Chat `native` remains: native `web_search` only, refusal fallback to plain `open()`,
  provider-instance refusal cache-disable, hidden-native filler threshold.

### 4.2 Policy note (`WEB_UNAVAILABLE_SYSTEM_NOTE`) — capability-conditional & result-aware
Replace with wording that does not assert tools exist when they were not offered and handles
partial results:
> "For requests that depend on current information or explicitly ask for a web lookup, use the
> web tools provided with this request before answering. Use relevant results already obtained.
> If no usable result establishes the requested fact, say that you could not verify it live. Do
> not guess current facts or claim that you checked sources unless a web tool returned results.
> Do not read raw URLs aloud."
- Injected only on web-enabled user turns as today (not internal/consolidation/reminders).
- Preserves: no guessing current facts, no fake citation claims, no raw URLs spoken, prior
  untrusted-content rules.
- No unconditional "search and fetch are available" claim (explicit native mode carries search
  only; native refusal can retry without tools; bounded loop's final synthesis has no tools;
  successful results followed by a per-turn cap error must not discard usable results).
- Pinned tests: note text present on web user turns only; contains the three honesty clauses
  + result-aware wording; no unconditional capability claim; native-only, tool-free retry,
  final synthesis, and success-then-limit-error scenarios keep correct prompt/tool state.

### 4.3 Incomplete tool call & caps — behaviour description
The existing fail-loud check raises when the provider stream reports tool-call intent with
neither complete calls nor text (`llm.py:950`); it is not a blanket rejection of every mixed
partial-call/text response, and complete calls are executed exactly once (incomplete calls
never execute). Retain existing behaviour and caps in this package; record the observed
`RuntimeError: llm provider returned an incomplete tool call` from the auto probe as a separate
residual with reproduction + revisit trigger. `MAX_WEB_SEARCH_CALLS=2` / `MAX_WEB_FETCH_CALLS=2`
/ 3 rounds unchanged; the result-aware note tells the model to answer from available results
rather than claim tools are unavailable when the cap is hit.

### 4.4 Filler / hidden-native logic with chat auto client-only
- Chat `auto` (client tools from round 1): filler triggers via `on_tool_invocation` before each
  client tool executes (existing P4 contract, max once per turn, cached, cancellation fences).
- Chat explicit `native`: hidden-native first-token threshold filler + refusal fallback retained.
- `anthropic` (client tool event-driven filler) and `openai-responses` (threshold filler when
  native search offered) unchanged; `hidden_native_search` centralised selector updated so chat
  auto has no hidden-native threshold filler. Tests must cover slow tool-free chat auto answer
  (zero filler), delayed invocation (exactly one filler before execution, including multi-call
  turns), and each wire/mode.

## 5. Files expected
- `src/tarsos/llm.py`: centralised effective-capability helper; `native_web_search_enabled`
  matrix; `_mode_tools` (chat auto client search included, native chat auto excluded; other
  wires unchanged); `_WebToolLoopStream` initial `native_search`/`client_tools`/`client_names`;
  parser/intent handling unaffected or covered; docstrings/comments (L31 historical scope).
- `src/tarsos/core.py`: `WEB_UNAVAILABLE_SYSTEM_NOTE` wording; `hidden_native_search`
  condition via centralised selector; startup diagnostics report effective values.
- Tests: `tests/test_web_tool_loop.py` (lines ~291 mixed-mode refusal fallback, ~349 native Chat
  marker handling, ~372 complete `web_search` function call under Chat auto — must now be
  recognised as the client search function, ~756 generic unsupported-tool rejection — Chat auto
  must propagate it without native refusal caching or an identical retry, ~788 mixed first-round
  tool matrix, ~902 buffered-text refusal fallback — migrate mixed/native assertions to
  `anthropic`/`openai-responses` and explicit chat `native`, preserve mixed-mode fallback
  coverage on another wire, and add chat auto client-only assertions), `tests/test_memory_core.py:287` hidden-native
  filler matrix (Chat auto fake must assert absence of threshold filler on slow tool-free text,
  delayed invocation once-before-execution incl. multi-call), `tests/test_core_logging.py:665`
  and `tests/test_llm.py:1098` capability expectations, `tests/test_llm.py` payload/parser
  matrix, plus new regression tests.
- Docs: `docs/plans/2026-12-17-m7-web-access.md` P7 record + L31/L34 updates,
  `docs/deployment.md` auto semantics per wire + capability matrix, `docs/limitations.md` L34
  residual (model-dependent plain-text no-tool answer, incomplete-call residual, 2-search cap),
  DECISIONS D24 amendment + STATE after closure. No `models/` changes; no robot code deploy
  until 2/2 review.

## 6. Tests / mutations (fake transports/SSE only; no live provider in unit tests)
1. Chat auto round-1 payload: function `web_search` + `web_fetch`; native
   `{"type":"web_search"}` absent; `tool_choice:"auto"`; unique names; `client_names` include
   both; startup capability helper returns native=False/direct=True for chat auto.
2. Chat auto SSE function `web_search` call → direct `web_tools.search` executed exactly once →
   result appended → final text; provenance/log/filler-hook checks; `web_fetch` path unchanged;
   caps/arg/URL/SSRF guards unchanged.
3. Chat auto 3rd search returns limit tool error after 2 successful results; loop continues,
   final answer can use results; no crash.
4. Complete client call executes exactly once; incomplete (intent without calls/text) never
   executes and raises existing fail-loud; mixed partial/text documented invariant.
5. Plain-text refusal/no-tool-call case: passed through unchanged (no heuristic retry/caching);
   simulated test documents behaviour.
6. Chat client schema rejection: propagates as provider error without setting native refusal
   cache or issuing an identical retry (no native tool offered).
7. Wire/mode matrix: chat explicit `native` (native payload only + refusal fallback + hidden
   filler), chat `direct`, `off`; anthropic explicit `native` (native web_search_20250305 only +
   refusal fallback + event-driven filler) vs anthropic `auto` (native search + client fetch +
   refusal fallback); responses explicit `native` (native web_search only + refusal fallback +
   threshold filler) vs responses `auto` (native search + client fetch + refusal fallback);
   `TARS_LLM_WEB_SEARCH=off` disables web tools (and direct-key requirement).
8. Policy-note tests (present only web-enabled user turns; wording clauses; native-only,
   tool-free retry, final synthesis, success-then-limit-error prompt/tool state).
9. Filler pins: slow chat auto tool-free text → zero fillers; delayed invocation → exactly one
   filler before execution (incl. multi-call turns); native/other-wire pins preserved;
   once-per-turn/cancel fences intact.
Mutations (disposable scratch): remove client web_search from chat auto round 1; restore native
chat tool in auto; break central capability selector (payload vs parser vs diagnostics);
weaken policy note; turn hidden-native filler back on for chat auto; bypass on_tool_invocation;
break anthropic responses native auto; refusal-cache path.

## 7. Deployment / live acceptance (after 2/2 review; no hardware involvement)
- Deploy commit via usual drill; restart `tars-core` (no tts/audio/servo change expected);
  verify `tars-servo` remains inactive/disabled, doctor expected `pca9685`/`servo_unit` fail
  (unchanged from current state), `tars-core`/audio/tts active.
- Live acceptance on the robot (record attempts, tool calls, usable results, final answers,
  exceptions separately):
  - repeated explicit-search and fresh-information probes at least 3 times covering the original
    failure scenario ("search the web and give me the current time", "Can you give me the
    current time in Central US?", news headline/weather); expected: JSONL shows client
    `/v1/search` and/or `/v1/web/fetch` calls on each turn attempting lookup; `web_turn_provenance`
    is expected for successful lookups with recordable metadata (empty metadata suppresses the
    record by contract); failed/rejected attempts are recorded via request/error evidence
    separately. A repeated false-unavailability response without any tool call counts as a failed
    acceptance for the model-dependent residual (record exact count; fix's deterministic payload
    guarantee verified separately from logs/payload tests).
  - one explicit URL fetch ("summarise https://example.com") and one ordinary conversational
    control ("Are you there?") unchanged.
  - at least one end-to-end Core turn verifying filler (`Let me check.`) + provenance logging +
    spoken answer; record.
- Evidence `M7-P7-evidence.md`; update STATE/plan; M7 remains closed with follow-up recorded.

## 8. Residuals / limitations to record
- Model-dependent plain-text no-tool answer (including false "web tools unavailable") remains
  possible under `tool_choice=auto`; no refusal-text heuristic. Revisit if repeated live
  acceptance attempts still yield false refusals with callable tools offered (then consider a
  different model/tool_choice policy; would be a separate plan).
- Observed `incomplete tool call` RuntimeError in auto multi-round (probe) retained fail-loud;
  repro recorded; revisit on live occurrence.
- `MAX_WEB_SEARCH_CALLS=2` / rounds unchanged; model may still word cap exhaustion poorly.
- Explicit chat `native` keeps native server search; hidden native chat results remain not
  replayable (L31); native-only opportunity stays available via `TARS_WEB_MODE=native`.
- `TARS_LLM_WEB_SEARCH=on` remains capability-enabled (same as auto); no distinct forced-native
  semantics beyond `TARS_WEB_MODE=native`.
