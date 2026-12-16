# Voice natural + classic — round 2, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `bc4920f..04b4153`. **SIGN-OFF: APPROVED** — all R1 findings FIXED/PARTIAL nit (ambient
TARS_TTS_ACK_FILE — fixed in fixture `ed28638`); classic verified clean (flanger waveform r≈1.0 vs
SoX, pitch constant, stage order, validation, required filters, v5 pin unchanged). P3s: limiter
ceiling not streaming equivalent of SoX gain -n (ceiling not per-file normalizer; quiet clauses not
boosted) — reworded; ack hash lacked input_rate_hz — fixed; voice-classic not archived — archived;
target_lufs advisory — set to measured oracle values. Orchestrator applied in `ed28638`.
