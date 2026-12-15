# M2 P5b evidence — the real brain (streaming LLM via OmniRoute)

Branch `main` @ `4e785dc` (P1–P5a approved & deployed live; P4.5 in
review) → three commits, tests first per part, bounded runs
throughout. Deployed `~/TARS-OS` on the robot was **not** touched
(verified after the run: `core.py` mtime still 2026-12-14,
tars-core/tars-tts/tars-audio all `active` before and after, no
service restarted); all robot work ran from `~/tars-os-test`
(single-source rsync **without** `--delete`, whisper/CAM++ model
dirs excluded) plus a throwaway live-check script, removed after.

Suites: laptop **1023 passed / 3 skipped** (baseline 993/3; +30 new);
Pi **1026 passed / 0 skipped** (baseline 996; +30); mypy strict clean
(19 files); ruff clean on both platforms. (The `-q` summary line is
suppressed by this repo's config; counts are the progress-char counts
with exit 0 and zero `F`.)

## What shipped (TARS-OS commits)

- `579c5c5` Part 1 — real streaming providers in `tarsos.llm`:
  - `openai-compatible`: `POST {base}/chat/completions`, `stream:true`,
    SSE `data:` lines, `[DONE]` stops, `choices[0].delta.content`
    deltas, `Authorization: Bearer`. Chunk-boundary safe (the fake
    transports split bytes mid-line/mid-JSON).
  - `anthropic`: `POST {base}/messages`, `x-api-key`,
    `anthropic-version: 2023-06-01`, system prompt top-level,
    `max_tokens` always sent (default 1024); `content_block_delta`
    text, `message_stop` stops, `error` events raise.
  - Non-200 → `RuntimeError` with status + first 300 chars of body,
    **api key redacted even if a hostile body echoes it** (unit-tested);
    malformed SSE JSON raises; transport timeouts propagate as
    `httpx.TimeoutException`; `abort()` stops iteration between
    chunks (task cancel closes the response for a hung stream).
  - Registry: unknown provider/language refused at load as before.
    The provider name **is** the protocol — there is no separate
    `TARS_LLM_PROTOCOL`.
  - Config precedence (stated in the module docstring): explicit
    constructor arg > env (`TARS_LLM_BASE_URL/MODEL/API_KEY/
    MAX_TOKENS/TEMPERATURE`) > `[llm]` table of
    `paths.secrets_path()` (`base_url/model/api_key`, read once at
    startup) > D17 defaults (`https://omniroute.fiorinis.com/v1`,
    `auto-fast-free`). Missing key or malformed secrets file =
    startup refusal naming both sources; the stub reads neither.
    Timeouts: connect 10 s, read 90 s (per chunk), write/pool 10 s.
  - RED first: 17 new tests failed (unknown provider / TypeError);
    GREEN incl. a real-HTTP test against a local stdlib fake server.
- `ad7a0e8` Part 2 — turn-engine integration in `core.py`:
  - Prompt composition (design §9.3 minimal): short editable
    `SYSTEM_PROMPT` (concise spoken replies, no markdown/lists) +
    bounded in-session history + current transcript, snapshotted
    synchronously at `StartThinking`.
  - History: last 10 (user, assistant) pairs / 8000 chars, oldest
    evicted first, single oversized pair tail-truncated; cleared by
    the reducer's `CloseSession` effect and on session adoption.
    Only cleanly streamed replies are recorded — before `end_turn`
    (after it, the `TtsDone`→FOLLOW_UP transition legitimately
    clears the generation fence; an end-turn failure aborts the
    session, whose `CloseSession` clears history again — found by a
    failing E2E test, not by inspection).
  - `PendingQuestionAsked`: heuristic = last sentence ending in `?`
    (sentence start resets only at terminators followed by
    whitespace/end, so `3.14` is safe). Emitted **before**
    `end_turn`, waiting a bounded 2 s for SPEAKING (the reducer only
    arms it there; `TtsFirstFrame` is async from tts). On timeout
    the arm is dropped fail-closed and the turn still ends.
    `deadline_ms=None` (reducer default/clamp 2.5 s), empty
    permitted answers (reducer derives the explicit set),
    `question_id = turn-{id}-gen-{generation}` (stable).
    Limits stated in the docstring: rhetorical questions arm too,
    `?`-less questions are missed, only the last question arms,
    quoted `?` counts, the echo stub can arm it.
  - P5a fences untouched (generation/token/boot); provider/channel
    errors → `TurnFailed` with exact ids as before; `THINK_TIMEOUT`
    (15 s, reducer) + abort/cancel bounds a hung provider in
    THINKING — the 90 s read timeout is not the turn bound.
  - RED first: 13 new tests (history bounds/clear/adoption, the
    heuristic, pending arm + derived `("tea","coffee")` answers,
    one-token `yes` admitted via rule (c) E2E through the real
    reducer, history prefix + session-close clear E2E, failed turn
    not recorded, bounded wait without FirstFrame).
- `563046b` Part 3 — docs: `docs/deployment.md` env table +
  precedence, `tars-core.service` comment (shipped unit keeps the
  `stub` default; the robot enables `openai-compatible` via drop-in),
  M2 plan §1.3 P5b RESULT note. No `THIRD-PARTY.md` change (httpx
  was already a core dependency).

## Live OmniRoute check (2026-12-15, from the robot, no deploy)

Throwaway script in `~/tars-os-test` (removed after): staged secret
via `TARS_SECRETS_FILE=/etc/tars/secrets.toml`, provider built exactly
as production would (`build_llm_provider()`, env
`TARS_LLM_PROVIDER=openai-compatible` → base
`https://omniroute.fiorinis.com/v1`, model `auto-fast-free` from
secrets). Two runs, prompt `Say: test` through `compose_messages`
(system prompt + user turn), streamed:

| run | protocol | TTFT | total | chunks | reply |
|---|---|---|---|---|---|
| 1 | openai-compatible | 809 ms | 941 ms | 2 | `Test acknowledged. How can I help you?` |
| 1 | anthropic | 852 ms | 943 ms | 2 | `Test confirmed, everything is operating normally.` |
| 2 | openai-compatible | 713 ms | 755 ms | 2 | `Test confirmed, functioning normally.` |
| 2 | anthropic | 626 ms | 659 ms | 2 | `Test confirmed. All systems nominal.` |

Both OmniRoute protocols answer from the robot; TTFT ≈ 0.63–0.85 s
(n=2 per protocol; consistent with D17's earlier 0.66 s probe).

**Turn engine in-process** (real `CoreLoop` on an isolated bus socket
under `~/tars-p5b-run/`, real provider, fake tts client emitting
FirstFrame/Done over the real event path — the deployed core/tts
sockets were never touched): Tap → transcript
`Say exactly: TARS is online.` → THINKING → clauses to the fake tts
→ FOLLOW_UP in **668 ms / 707 ms** (two runs; dominated by the LLM,
fake tts synthesis is instant), synthesized text run 1
`TARS is online.`, run 2 `T A R S is online.` (model spelled it out —
verbatim, recorded as-is), history recorded 1 pair, no
`last_error`, no pending question armed (statement reply). The
mic/STT path itself is P1–P4's and was not re-exercised; transcript
was injected at exact ids (the harness allowance from the brief).

## Hardware vs injected — stated plainly

- Hardware: the Pi, its network path to OmniRoute, real HTTPS/SSE
  streaming, real `CoreLoop` process logic. Injected: the transcript
  (exact-id bus events), the tts client (no Piper, no audio), the
  bus socket location.
- Unit tests: fake transports (`httpx.MockTransport`, custom async
  byte streams with gated/hanging bodies) + one real-HTTP test
  against a local stdlib server. No test talks to OmniRoute.
- Not measured: end-to-end spoken latency with real TTS (P6 soak),
  pending-question arming against a live LLM question (the arm path
  is unit/E2E-proven with scripted replies; the live replies above
  happened to be statements), anthropic-direct against
  api.anthropic.com (needs an explicit model/base; untested live).

## Thin spots / risks carried forward

- `TARS_LLM_MODEL` default `auto-fast-free` suits OmniRoute for both
  protocols; an anthropic-direct deployment must set base+model or
  it fails at the API, not at startup.
- The 2 s SPEAKING wait delays `end_turn` only when a question was
  detected and FirstFrame is slow; the reducer's 2.5 s window runs
  from when it processes the event, so a slow FirstFrame shifts the
  window later than the audible question end.
- History is in-memory per session (by design; M3 adds persistent
  memory). Key rotation requires a tars-core restart.
- Next step to enable on the robot is operator config only: a
  `tars-core.service.d` drop-in with
  `Environment=TARS_LLM_PROVIDER=openai-compatible` (the unit ships
  `stub`); secrets already staged per D17.
