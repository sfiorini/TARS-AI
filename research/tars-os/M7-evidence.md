# M7 Web access — closure evidence (2026-12-18)

Status: **M7 CLOSED** — P1–P6 implemented, formally reviewed (2/2 each), deployed and live-verified.
Deployed robot commit: `a4899ca` on top of P1–P5 (`4de8019`, `0e37781`, `a281611`, `caad827`,
`467c51f`/`03eabe9`); docs closure `f46aa09` + this evidence. Robot `tars` (`192.168.254.156`),
boot_generation `54-ae28fbe2dee343e785da92909a782535`, state IDLE normal, doctor 8/9 (PCA9685
only — expected until M6 P4).

Package evidence files: `M7-P1-evidence.md`, `M7-P2-evidence.md`, `M7-P3a-evidence.md`,
`M7-P3b-evidence.md`, `M7-P4-evidence.md`, `M7-P5-evidence.md`, this file (P6 + milestone).
Review ledgers: `review-m7p1-*` … `review-m7p5-*`, `review-m7p6fix-r{1,2,3}-*`.

## P6 live verification (owner-present, deployed robot)
Owner-present session 2026-12-18 on deployed `03eabe9` (voice mike + pitch50; `[tts].ack_phrases =
["Yes?", "Listening."]`; `TARS_WEB_MODE=auto`; model `auto-fast-free` via OmniRoute):
- Wake-ack rotation heard: `Yes?` then `Listening.` (per-phrase cached WAVs, no synthesis).
- News question → filler `Let me check.` → fresh answer. Logs: direct `web_fetch` firecrawl 500 →
  tavily fallback; `web_search` firecrawl 5 results; bounded `web_turn_provenance` logged;
  chat-wire citations empty (upstream metadata absence — L34).
- URL fetch: "summarise https://cnn.com" → direct firecrawl `/web/fetch` 200, page summarized.
  (earlier misheard `htbscnn.com` returned zero results gracefully).
- Failure: `https://example.invalid` → honest placeholder answer, no hang/crash.

### Finding 1 — wake-only utterance opened spurious command turns (FIXED, 2/2, deployed)
Evidence: memory turns 385/387/391/395/399 (`"8 hours"`, `"8 cars"`, `"in cars"`, `"he does"`)
→ nonsense LLM replies; and hidden-native filler after ack. Root cause: LISTENING seeds 1.5 s
pre-roll containing the wake phrase; its live tail triggered SpeechStart→VadSilence→GATING→STT;
STT misheard the wake phrase; `Source.WAKE` gate bypass admitted the non-empty transcript as a
command. Fix (`4257744` checkpoint + `e77c67b` + R1 fixes `574218d` + docs `71d1025`/`a4899ca`):
- anonymous hit-endpoint bookkeeping (`_total_16k`, `_wake_fed_16k`, `_wake_hit_end_16k`), armed
  and always-on paths; epoch→absolute `base + e` with clamp;
- `Source.WAKE` `StartCapture(seed_preroll=True)` trims pre-roll to the hit endpoint; tap/follow-up
  unchanged;
- 300 ms post-hit tail guard (frames recorded+voiced, detector not fed); voiced flags recomputed
  over the trimmed seed (wake phrase no longer pads 1200 ms anchor crossing);
- ack-playback guard: tts `AckDone{turn_id, ack_id, boot_generation}` after ack audible end +
  0.30 s tail (or immediately on skip/fail) → reducer relay `AckPlaybackEnded{turn_id, ack_id}`
  → audio releases the per-PlayAck guard + 250 ms decay; guard survives StartCapture, cleared on
  StopCapture/CloseSession/RestartAudio, 12 s local bound; newest PlayAck wins;
- `effect.source == Source.WAKE` value check; L37 register row; L1 extension.
Review rounds: R1 both REJECTED (qwen4 P2 mapping tests/docs; deepseek P1 ack guard, P2 mapping,
3 P3); R2 deepseek APPROVED / qwen4 rejected stale plan sentence + record claim; R3 both APPROVED
at `a4899ca`. Verification: laptop 2,778 passed/7 skipped, Pi 2,781/4, mypy strict 35 files, ruff
clean; 12/12 implementer mutations + orchestrator/reviewer re-kills (epoch/base math, fed
increments, trim, guard, ack guard arm/release/pair/relay, decay, bound, absolute window).
Ack-residual probe on the real path: peak −48 dBFS, Silero max prob 0.002 (did not reproduce for
default ack clips; guard still added for louder/longer configured acks).

Owner live retest after deploy `a4899ca` (2026-12-18, robot): said only "Hey Tars" a few times and
stayed silent — **no spurious turns/replies**, just one of the two acks each time; news question
with **"Let me check." filler** → fresh answer; wake + post-ack "count slowly to five" → counted
1–5. DB: 13 wake sessions, only 3 user turns matching the real questions; transcripts omit the
wake word ("What's the top US top news of the day?", "the latest US top news of the day.",
"count slowly to five"). Note: owner reports sometimes needing to repeat "Hey Tars" before wake —
tracked by L3 (detector false-reject gates pending M12 Owner Training; level-sensitive detector).

### Finding 2 — wake during TARS speech does not stop playback (owner chose (a): accept/document)
Live recordings of the deployed `echo_cancel_source` stream (16 kHz) during playback show S1b
AEC residual bursts: peak 0.503 (the ±0.500 ceiling), RMS 0.174/−15 dBFS, dominant 370/480 Hz
tonal ringing, ~16 dB above owner speech RMS 0.028. Offline `OwnerSpotter` replay: no candidate
near the in-playback wake attempts (per-second max two-frame score < −1.0; threshold 0.0, cutoff
0.75); same root cause as L1 (barge-in OFF). The reducer wake path is intact; the acoustic stream
masks the phrase. Owner decision (a) 2026-12-18: accept and document as an L1 extension —
voice cannot interrupt TARS mid-reply; cancellation while speaking is via authenticated
`POST /api/tap` only (UI tap button planned M10); revisit via AEC/wake-during-playback spike or
hardware change. Recorded `docs/limitations.md` L1 + `DECISIONS.md`.

### Native provider live probes (post-deploy, `open_with_web_search`)
- `anthropic`: 156 chars — fresh NASA Webb headline + all-NASA-news URL.
- `openai-responses`: 212 chars — fresh NASA Moon Base headline + nasa.gov URL.
- chat `openai-compatible` native+client tool loop exercised live in the owner session above.
- Citations metadata empty on anthropic/responses probes (upstream annotation absence — L34).

## Residuals carried out of M7
- L28 OmniRoute-side DNS/redirect residual; L30 untrusted fetched content; L31 chat hidden-native
  search objects not replayable; L32 hidden-native filler false positive; L33 40 s web timeout
  bound; L34 citations/attribution; L35–L36 fail-soft optional config; L37 wake-seed trim +
  tail/ack guards and anchor tradeoffs.
- Wake detector false-reject rate and always-on false-accept gates remain pending M12 Owner
  Training (L3); owner live comment "sometimes have to repeat Hey TARS" noted here.
- Reported by owner in live use: current conversations/web search judged "way better than the
  original TARS-AI code" (`M7-P3b-evidence.md` owner confirmation).

## Next
M6 P4 (`tars-servo` process + core/emotion-bias integration + doctor — initializes PCA9685 and
should clear the expected doctor FAIL), then M6 P5 Studio, M6 P6 hardware (owner go), M8 Skills,
M9 MCP, M10 Display & soak, M11 Docs site, M12 Owner Training.
