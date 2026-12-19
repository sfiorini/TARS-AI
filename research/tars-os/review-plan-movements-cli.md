# Plan review — movement CLI, associations, deterministic voice-by-name (gpt-6.3-astra medium)
R1 REJECTED: live-test current-monitor/abort contract; word-boundary matching authorizes
negations/questions/hypotheticals; execution/completion ack; idle playback indefinite (audio
clock/60s×2000 segments); standing guard only COSPEECH; dedicated IDLE dispatch fencing; user
library loading/reload/collisions; LLM movement tool new physical authority boundary (defer
P7b/M8); voice turn-completion/co-speech policy; registry identity/activation; auth origin/token
config; scope trim + mutation gates.
R2 REJECTED: interrupted dispatch cancellation (request id mandatory, idempotent cancel, CLI
finally de-energise mandatory readback); punctuation normalization authorizes questions/
registered negations/collisions; servo-side request binding session/revision/boot/expiry +
owner-health-only attestation.
R3 REJECTED: request_id optional wording; stopped health not proof of de-energisation (clean_stop
swallows write errors; require cleanup report + mandatory readback); cancel fence for enqueued
play; post-enqueue stale-edit detection (shared writer lock + acceptance-time current hash).
R4 REJECTED: cancellation cannot win during FIFO acceptance (separate ingestion/validation
worker + atomic arbitration); MODE1 sleep readback mandatory; fully bound voice dispatch
(core-minted request id + voice authorization; no unbound GestureCue/PlayGesture); wording.
R5 REJECTED: doc contradictions only — worker-exclusive validation (receiver no disk I/O),
single dedicated bound interactive effect everywhere (CLI-generated vs core-generated UUID;
GestureCue co-speech only), adopted reload/voice wording.
R6 APPROVED (one non-blocking P3 folded: after-restart reload test expectation no old snapshot
retention). Plan locked 2026-12-19.
