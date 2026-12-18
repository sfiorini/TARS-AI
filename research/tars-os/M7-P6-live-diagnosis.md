# M7 P6 live Pi verification — diagnosis note (2026-12-18)

Owner-present session on `tars` (`stefano@192.168.254.156`), deployed `03eabe9` (M7 P5).
Config: `[tts].ack_phrases = ["Yes?", "Listening."]`, `TARS_WEB_MODE=auto`, voice mike + pitch50,
`boot_generation 53-7deb75185f7c4a3baa96896783a44945`, audio source `echo_cancel_source`,
always-on wake on, tap enabled, doctor 8/9 (PCA9685 only until M6 P4).

## What passed live
- Wake-ack rotation: first wake heard "Yes?", second "Listening." (cached per-phrase WAVs warmed).
- News question: filler "Let me check." heard, fresh answer returned (turn 8: direct `web_fetch`
  firecrawl 500 → tavily fallback, `web_search` firecrawl 5 results; web_turn_provenance logged;
  native chat wire citations empty — upstream expected).
- URL fetch: "summarise https://cnn.com" → direct firecrawl `/web/fetch` HTTP 200, summarized
  (earlier misheard `htbscnn.com` returned zero results gracefully).
- Failure: `https://example.invalid` → honest placeholder answer, no hang/crash.

## Finding 1 — wake-only phrase creates a spurious command turn (code/design gap; FIXING)
Owner reports and live DB confirm: after saying only "Hey Tars" (waiting for ack), STT transcribed
the wake phrase itself and the wake-bypass gate sent it to the LLM as a user command.
Memory `turns` evidence (local times):
- row 385 "8 hours" → 386 assistant "Acknowledged, Stefano. Setting course for eight hours…"
- row 387 "8 hours" → 388 assistant "Another eight hours at full burn…"
- row 391 "8 cars" → 392 assistant "Still managing that fleet of eight vehicles…"
- row 395 "in cars" → 396 assistant "Are we still talking about those eight cars…"
- row 399 "he does" → 400 assistant "Affirmative, Stefano. What are we discussing today?"
- row 403 "It does. Count slowly to 20." → 404 counting (this one had the real command too).
Root cause: `AudioController._on_start_capture(seed_preroll=True)` (src/tarsos/audio.py) seeds the
whole 1.5 s pre-roll ring, which contains the wake phrase, into `capture_buffer` and computes its
voiced flags for the STT trim. The end of the wake utterance spills into live audio after
StartCapture, so the endpoint detector fires `SpeechStart`→`VadSilence`, GATING transcribes the
seeded buffer (wake phrase included, misheard as "8 hours"/"8 cars" etc.), transcript is non-empty,
and `Source.WAKE in Source.gate_bypassing()` admits it to THINKING. The "Let me check." filler after
the ack in the owner's report is the P4 hidden-native-web filler firing on that spurious turn's
latency. When the owner says "Hey Tars, <question>" in one breath it happens to work because the
command words are present too.

Fix in progress (delegated): exclude the wake phrase audio from the seeded capture on
`Source.WAKE` turns while keeping post-wake (ATTENDING-latency and same-breath command) audio;
regression tests for wake-only silence (no turn, clean NO_SPEECH/IDLE), same-breath command,
post-ack command, tap/follow-up unchanged, armed+always-on paths, anchor/voiced_ms effects.

## Finding 2 — "Hey Tars" during TARS speech does not stop playback (AEC residual; L1-class)
Owner reports saying "Hey Tars" during an answer does not stop speech. Two live recordings of the
actual `echo_cancel_source` stream (`/tmp/bargein*-{echo,out}.raw` on robot; both files are the
same 16 kHz stream, ~5.5 ms offset) analysed:
- Offline `OwnerSpotter` on the recording: only the pre-turn wake hit is detected (13:58 run hit at
  23.36 s; 14:02 run hit at 12.39 s). Around the in-playback wake attempts no candidate reaches
  the cutoff/threshold (per-second max two-frame score < -1.0, threshold 0.0, cutoff 0.75).
- The playback periods in the capture are dominated by AEC residual bursts with the exact S1b
  signature: peak 0.503 (the ±0.500 post-AEC ceiling), RMS 0.174 (-15 dBFS), dominant frequencies
  370/480 Hz tonal ringing, i.e. ~16 dB above the owner's speech RMS (0.028 / peak 0.156 during
  "Hey Tars" / commands). The user's voice is masked/degraded in the post-AEC stream while TARS
  speaks. `S1b-onset-evidence.md` already documents this residual ("tonal burst energy", worst
  window residual above owner speech) and that double-talk was never measured; L1 ships barge-in
  OFF for exactly this reason.
- Code path is intact: the wake spotter is fed every block in D18 always-on (`_pump_wake_locked`),
  the reducer's `WakeDetected` handling cancels THINKING/SPEAKING (teardown + PlayAck), and the
  live recording is the same stream the spotter consumes. No code change fixes acoustic masking.
- Consequence: the design's `SPEAKING + WAKE_DETECTED → ATTENDING` (cancel speech) row and the L1
  wording "tap/wake are the only turn starters while speaking" are not met for voice wake during
  playback; only the web `POST /api/tap` path (authenticated) cancels today.
- Owner decision requested: accept & document as an L1 extension/limitation, or commission an
  AEC/wake-during-playback spike (persistent-stream double-talk, raw-mic vs post-AEC wake detection,
  AEC options / playback level); no quick code fix. Recorded here pending decision.

## Still owed for P6 closure
- Live repeat after Finding 1 fix: wake-only silence → no turn; "Hey Tars, <question>" same breath;
  post-ack command; (cancel retest depending on Finding 2 decision).
- Native provider tool paths live exercise: anthropic + openai-responses (`open_with_web_search`
  / `open_with_web_tools`), beyond default openai-compatible chat.
- `M7-evidence.md`, plan/STATE closure, update L1/limitations.

## Addendum (orchestrator probe, 2026-12-18 16:11 local) — ack playback residual measurement (P1 context)
While evaluating deepseek R1 P1 (wake-tail guard ends at hit+300 ms while the wake ack is still
playing from the same transition), measured the deployed path directly: captured
`echo_cancel_source` (16 kHz mono s16) on the robot while playing the two cached wake ack WAVs
through `echo_cancel_sink` via `pw-play` (`Yes?` then `Listening.`, 5.75 s capture). Result:
overall RMS −64.5 dBFS, peak 0.0039 (−48.1 dBFS peak), per-100 ms RMS −60.9…−66.4 dBFS;
Silero VAD max probability **0.002** across 179 frames (0 frames ≥ 0.5); PauseRuleEP fired no
Signal. So under this measurement the ack residual did not trigger VAD on the robot (the R1 P1
finding remains a real code gap for longer/louder ack phrases and acoustic variation, and the
fix will still key the guard to ack playback end).

## Deploy + native probes (2026-12-18, after 2/2 at a4899ca)
- Deployed `a4899ca` to robot `~/TARS-OS` (rsync excludes; restart tars-tts tars-audio tars-core):
  all units active, NRestarts=0, state IDLE normal, boot_generation
  `54-ae28fbe2dee343e785da92909a782535`, epoch 30, doctor 8/9 (PCA9685 only until M6 P4);
  tars-audio `echo_cancel_source` epoch 30 always_on_wake=True tap_enabled=True.
- Native provider live probes (`open_with_web_search`, same OmniRoute key/model):
  - `anthropic`: 156 chars — "Evidence Stacks Up: NASA's Webb Details Some of First Stars to
    Form", source URL all-nasa-news (citations tuple empty — L34).
  - `openai-responses`: 212 chars — "NASA Leaders, Gene Kranz to Discuss Moon Base Mission
    Control", source nasa.gov (citations tuple empty).
  (chat openai-compatible auto native+client fetch exercised live in the owner session earlier.)
- Owed: owner live retest wake-only silence (no turn) / same-breath / post-ack with rotation;
  then M7-evidence.md + M7 close.
