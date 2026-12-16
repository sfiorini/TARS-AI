# M2 P2 (STT) — round 1 review, opencode/deepseek-v4.1-flash-free (variant high)

Verdict: **SIGN-OFF: REJECTED**.

## Adjudications
- threads=2 ACCEPT (measured 1279 vs 1735 ms; only large ONNX session; env-overridable; re-measure P4)
- empty → TranscriptReady("") ACCEPT (F12-correct)
- worker results via pump() ACCEPT (residual queued-result window → P3 below)
- no word timestamps ACCEPT for MVP but **P2 exit criterion formally unmet** → record deferral
- model dir/hashes ACCEPT (sha256 fail-closed, no weights committed)

## Findings
- **[P1] Pre-roll seed captured but never decoded — slice drops it.** `_on_start_capture` sets
  `_live_origin = len(capture_buffer)` immediately after seeding; `_trimmed_capture_snapshot`
  decodes `capture_buffer[_live_origin:]`, `_voiced_frames` covers only live frames → the seed is
  never decoded; the whole purpose (command in same breath as wake word) is defeated at ASR.
  Verified empirically: 1 s voiced ring seed + live silence → 16000 zero samples decoded.
  Fix: include seed in decoded buffer; test pumps audio BEFORE StartCapture(seed_preroll=True).
- **[P2] Word timestamps exit criterion not met.** SttFinal.words tuple[str,...] per approved M1
  domain; plan P2 row says "word timestamps"; design §6.1 Final.words (text,start,end). Accept MVP
  deferral per §6.1 fallback but amend P2 criterion/evidence: strings-only, timestamps Phase 2.
- **[P3] Deadline boundary inconsistent**: `>` after decode vs `>=` before decode and reducer.
- **[P3] `sherpa-onnx>=1.10` dep range vs measured 2.0.4; uv.lock untracked.** Pin/reconcile.
- **[P3] Queued STT results survive teardown** (`_stt_results` not cleared on generation bump).
- **[P3] `MemoryMax=1G` margin with whisper unverified** (453 MB RSS + numpy/ORT/Silero) — flag
  for S4/P6 before P4 adds more ONNX sessions.
