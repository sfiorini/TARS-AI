# M2 P3 (+P3b+addendum) — round 1 review, antigravity/gemini-4-hydrogen (xhigh)

Scope 11 commits `398e801..2d74535`. Verdict: **SIGN-OFF: REJECTED** — 3 P1s.

## P1
1. **FfmpegDspChain._run injects 1.0 s dead silence between clauses and before every subsequent
   utterance.** Same as deepseek P1; adds: during the 1 s gap `acompressor` recovers to full makeup
   (+10.75 dB) → level spike into alimiter at clause 2 onset, recreating the S1b AEC burst pattern;
   `flush()` leaves pad_n unread → next utterance (including utt 1 when `ensure_ack()` synthesises at
   startup) starts with 1.0 s zeros; cancel-before-flush leaves stale tail + pad prepended to the
   next utterance. Reproduced: 2-clause utterance c1 0.500 s, c2 1.500 s (max 0 across [100..1000 ms]);
   utt2 after flush first sample >0.01 at 1001.98 ms; utt2 after cancel-without-flush 1000.02 ms.
   Explains evidence's "9.52 s"/"Yes? 1.88 s" durations and the prodpipe "Yes?" −18.2 LUFS miss.
2. **Concurrent `TtsController.cancel()` crashes `say()` and can respawn pw-play on a cancelled
   frame; `PwPlayBackend.abort()` waits 2.0 s before SIGKILL.** No lock between open/write and
   abort: Broken pipe RuntimeError (3/3 threaded trials) or uncaught AttributeError; cancel landing
   between gen check and write → write() sees not alive → open() respawns pw-play (pw-link poll up
   to 3 s) and plays a cancelled frame; generation=None reads stream.generation before _synthesize
   locks (TOCTOU); abort is 2 s terminate wait + kill. P3b timed cancel only against a stub.
3. **`PiperTtsStream.abort()` permanently wedges subsequent explicit-generation synthesis.** Same as
   deepseek P2; reproduced: abort(); gen=s.generation; synthesize("Hello", generation=gen) → 0 frames.

## P2
4. Unsynchronized shared `FfmpegDspChain` across streams (lock released across process()/flush());
   leaked ffmpeg child on shutdown (no close propagation; controller.close() only closes PwPlay);
   `main()` duplicate open() and warm() with DEFAULT language not tts_language(); serve_commands
   block-buffered stdout when piped; no main() tests.

## P3
docstring split mid-sentence; `bool("false")`→True on limiter_auto_level; NaN not rejected
(pitch/gain); warm() sets _voice before speaker map validation; _await_link spins 3 s after
process exit; service comment omits TARS_TTS_SPEAKER.

## Deviations
1 DSP v5 — ACCEPT constants with re-verification after P1 fix (prodpipe numbers distorted).
2 Abort tail — CONDITIONAL DEFER of sink-side acoustic measure to P6; REJECT current abort code
  (findings 2&3). 3 GPL — ACCEPT (verified). 4 TARS.onnx committed — ACCEPT. 5 speaker — ACCEPT.
6 warm-up/RSS — ACCEPT. 7 not deployed — ACCEPT.
