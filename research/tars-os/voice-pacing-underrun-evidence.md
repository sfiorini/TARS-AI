# Voice ack distortion — root cause: zero-lead pw-play pacing (2026-12-17)

Owner report: mike + pitch50 voice OK in story playback, but the short wake ack ("Yes?" after
"Hey Tars") is distorted.

## Investigation
- Deployed cached ack `models/ack-mike-none-cbf333f1.wav` (0.507 s, max 0.98, clean envelope,
  starts/ends near zero). Direct `pw-play --target echo_cancel_sink` of the file or fresh `Yes?`
  variants (raw/pitch50/untrimmed) sounded clean to owner; live wake/`POST /api/tap` ack distorted.
- Captured `echo_cancel_sink:monitor_MONO` during live wake and during `/api/tap` (deterministic
  reproduce). Live ack vs clean WAV: corr 0.71-0.77, least-squares gain 0.5-0.6, residual −22 dB,
  +30-40 dB energy above 8 kHz (HF garbage), per-20 ms corr 0.55-0.92. Direct CLI playback captured
  in the same session immediately after tap was bit-exact clean (corr 1.0, residual −120 dB).
- `strace -p <pw-play> -e read -xx` during `/api/tap`: pw-play reads **exactly** the 48,668 ack bytes
  (51 reads, byte-identical, once); monitor capture in the same run still distorted. So TTS wrote
  clean bytes; the fault is in feeding pace / pw-play.
- Independent feed test (`pw-play --target echo_cancel_sink --rate 48000 --channels 1 --format s16
  -a -`, raw ack bytes) measuring monitor capture vs clean WAV:
  - all-at-once: corr 1.0, residual −95 dB
  - just-in-time 10 ms chunks (sleep 10 ms between 960-byte writes, as PwPlayBackend `_pace_and_write`
    currently does with due=now): corr 0.69, gain 0.50, residual −21.8 dB, HF 39.1
  - same but 10 ms lock-step simple sleep: corr 0.686 (and smooth 9.5ms: 0.993)
  - lead chunks prefilled: **20 ms corr 1.0; 30/50/80 ms corr 1.0, residual −95 dB**
- Root cause: `PwPlayBackend._pace_and_write` wakes when `now >= due` and writes each 10 ms chunk
  at its exact due time (zero lookahead). From idle, pw-play starts with no buffered lead and
  underruns between chunks, producing the distortion; the short wake ack (starts from idle) is the
  clearest victim. Writing ahead by a small lead (≥20 ms measured) keeps pw-play's buffer filled.
- Fix dispatched: 40 ms pacing lookahead (`_PACE_LEAD_S = 0.04`) in `PwPlayBackend._pace_and_write`
  (write at `due - lead`, never sleep negative), chunk bytes/order and `audible_end` timeline
  unchanged, first chunk immediate (no added ack latency), regression test + both-platform verify.
