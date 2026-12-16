# M2 P5b — live verification on the robot (2026-12-15): real OmniRoute brain

Deployed: P4.5 + P5b + fixes (main @ 111...), units + drop-ins on ~/TARS-OS; core
`TARS_LLM_PROVIDER=openai-compatible` (drop-in tars-llm.conf), `[llm]` in /etc/tars/secrets.toml
(base https://omniroute.fiorinis.com/v1, model auto-fast-free). Startup logs: `llm provider:
openai-compatible`; `tars-audio speaker embedder ready … dim=512`; `STT provider ready`;
`wake spotter ready`; `tars-tts ready provider=piper voice=tars speaker_id=5`.

## Run 2 (with verdict observability log) — owner clips played to the raw output at LISTENING / FOLLOW_UP
| t (s) | state | turn | note |
|---|---|---|---|
| 0.00 | IDLE | 3 | |
| 0.01 | LISTENING | 4 | Tap → ack "Yes?" → u_00 (trimmed) played at onset |
| 2.97 | GATING | 4 | |
| 3.95 | THINKING | 4 | Whisper transcript ~1.0 s |
| 5.08 | SPEAKING | 4 | **real OmniRoute reply** first frame ~1.1 s after thinking |
| 8.08 | FOLLOW_UP | 4 | 3.0 s SPEAKING (paced by real audio) |
| 10.07 | LISTENING | 5 | follow-up u_01 played at FOLLOW_UP → SpeechStart accepted in window |
| 14.07 | GATING | 5 | |
| 15.27 | THINKING | 5 | **rule (a) accepted: verdict match confident sim=0.399 voiced_ms=2848** |
| 16.47 | SPEAKING | 5 | real reply 2 |
| 16.94 | FOLLOW_UP | 5 | |
| 18.46 | LISTENING | 6 | spurious SpeechStart ~1.5 s after TtsDone (own TTS tail / room) |
| 19.58 | GATING | 6 | |
| 20.17 | IDLE | 7 | verdict **unknown** voiced_ms=320 (<1200) → rejected, silently |

Verdict logs: turn 4 `match confident=True sim=0.719 voiced_ms=1920 anchor_v=1`; turn 5 `match
confident=True sim=0.399 voiced_ms=2848 anchor_v=1`; turn 6 `unknown (embedder=True anchor=True
anchor_active=True voiced_ms=320)`.

## Observations for P6
1. **Real brain works live**: Tap → question → OmniRoute `auto-fast-free` reply → TARS voice →
   FOLLOW_UP → **follow-up accepted via rule (a) with speaker verification** (sim 0.399 ≥ 0.30) →
   real second reply. End-of-speech→first audio ≈ 3.1 s (Whisper ~1.0 + LLM+TTS ~1.1 + gate).
2. **Live similarity is lower than clean clips** (0.72 / 0.40 vs 0.79 offline): capture includes
   pre-roll/TTS bleed. 0.399 is near the 0.30 MATCH threshold; calibration p5=0.229 means some
   owner turns may land in the grey zone → UNKNOWN → follow-up rejected (needs wake/tap). In run 1
   (no log yet) the follow-up was rejected exactly there. Threshold stays provisional (single-owner,
   no second human).
3. **Spurious follow-up from own TTS tail**: ~1.5 s after `TtsDone` a `SpeechStart` fired while the
   robot's audio was still audible/decaying (pw-play unpaced on short replies) → turn 6 LISTENING →
   GATING → UNKNOWN (voiced 320 ms) → IDLE, ending the FOLLOW_UP window early. Rejected safely (own
   TTS voice calibrated max 0.094 < 0.10 → MISMATCH confident would veto), but it curtails the
   window. P6: suppress `SpeechStart` during the playback tail / make `TtsDone` reflect audible end.
4. In run 1, before the observability commit, the same scenario rejected the follow-up at the gate
   deadline; with the log line (observability commit) it passed — similarity borderline explains it.
