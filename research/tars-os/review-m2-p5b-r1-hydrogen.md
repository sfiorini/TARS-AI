# M2 P5b — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope `4e785dc..563046b`. Local: 1023/3 skipped, mypy 19 files, ruff clean.
**SIGN-OFF: REJECTED** — 1 P1, 2 P2, 4 P3.

## Findings
- **[P1] PendingQuestionAsked starts its 2.5 s window before TTS finishes speaking** — emitted when
  the LLM stream ends / Clause-1 TtsFirstFrame; TtsFirstFrame fires on the first PCM frame of clause
  1; clauses play sequentially; question_asked_ms/deadline anchored on arrival; on a 2-sentence reply
  (SYSTEM_PROMPT asks for one) or any reply >2.5 s playback, the window expires before TtsDone →
  FOLLOW_UP, and even a 1.5 s question + 0.6 s VAD + 1.3 s Whisper > 2.5 s. FakeTtsClient 0 ms
  playback hid it. Fix: emit PendingQuestionAsked only when the question audio has finished writing
  (carry question/question_id on the control-channel `end` frame; tts emits PendingQuestionAsked on
  the bus just before TtsDone; removes the 2 s blocking wait too); E2E test with multi-second
  playback delay between TtsFirstFrame and TtsDone.
- **[P2] Truncation before redaction leaks key prefixes** — `_redact(body[:300], key)` /
  `_redact(payload[:120], key)`; a key straddling the cut becomes a non-matching prefix → leaks into
  TurnFailed.reason/state.json/jsonl. Fix: redact before slicing; truncate anthropic error detail
  after redaction; test key straddling offset 300/120.
- **[P2] OpenAI-compatible parser ignores in-stream SSE `error` payloads** — returns (None, False)
  when "choices" absent; a `data: {"error":...}` chunk mid-stream is dropped → truncated reply
  spoken + poisoned history, or "llm produced no reply". Fix: check data["error"] before choices,
  raise RuntimeError with redacted truncated details; test mirroring anthropic.
- **[P3] `_secrets_llm_table` dict() coercion** accepts non-table [llm]; `main()` reads secrets
  before `require_secrets_or_refuse()`. Fix: isinstance(raw, dict); validate_llm_config before
  require, build after.
- **[P3] GC-only stream teardown on early return** (`_run_turn` CancelledError/early returns don't
  aclose the async generator); dropped pending-question log at DEBUG suppressed at INFO → raise to
  WARNING/INFO.
- **[P3] `ConversationHistory._trim` can leave assistant=""** (Anthropic rejects HTTP 400); untested
  branches: explicit > env precedence, invalid MAX_TOKENS/TEMPERATURE, Anthropic system-only,
  redaction.
- **[P3] docs:** deployment.md omits 60 s speaking watchdog; `_pending_question` docstring omits
  abbreviation splits.

## Decisions
Provider-name-is-protocol ACCEPT; precedence/refusal/repr sound — redaction P2 + secrets-order P3
needed; HTTP streaming solid except OpenAI error P2; core integration rejected on PendingQuestion
timing P1 (prompt/history/fences sound); docs accepted with P3; anthropic-direct untested ACCEPT;
pending-question proof with scripted replies NOT ACCEPTABLE (hid P1); key rotation restart ACCEPT.
