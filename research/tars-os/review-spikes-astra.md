# Astra round-1 review — five hardware spikes

## Verdicts

- **S1** — establishes PipeWire feasibility; supports a *provisional* whisper `base.en` default; **acoustic gate still open**.
- **S2** — establishes burst feasibility; safety, comparative smoothness and recovery **still open**.
- **S4** — **fails thermal acceptance** (77.4 °C vs <75 °C gate) and omits much of the defined workload.
- **S5** — usable as optional armed-window functionality; **original shipping gate unmet**, and no reducer protocol exists for it.
- **Start M1 after correcting its reducer contracts.** No hardware rerun needed for the skeleton.
- Targeted S1/S4 repeats required before committing to full duplex; corrected S2 testing before powered motion.

## Turn-end before M1: **NO**

> "M1 can consume a provider-neutral endpoint decision with deterministic events for incomplete speech,
> completion, resumption, timeout and failure. Smart Turn can be replaced by a silence-based endpoint
> provider without changing that FSM. Fix attempt identity, transcript readiness and timer semantics
> now, then run S3 at the beginning of M2."

## P0 findings

### P0-1 — The "motionless" protocol test commanded all ten servos
The harness wrote 1500–1590 µs to all ten channels, then benchmarked 200 frames of simultaneous
1500 µs commands, twice. Shutdown wrote identical ON/OFF counts, which the datasheet warns against.
The initial probe also reported ON counters as duty cycles (duty is OFF−ON).
**My claim "nothing can move yet" was false.** Ten servos were energised. Harmless only because the
robot was on its back.
Fix: withdraw the zero-motion and guaranteed-off claims; require verified rail isolation for
protocol-only tests, explicit `FULL_OFF` encoding with readback, and establish final chip state.

### P0-2 — Whisper can miss the gate deadline and produce an empty or repeated command
Batch whisper averages **1233 ms** before remaining gate work; the gate deadline is **1200 ms**.
The reducer lets explicit turns bypass the gate with **no transcript**, and follow-ups **retain the
previous transcript**. Astra executed the M1 reducer examples in memory: a tap then deadline produced
`THINKING` with `""`; a later timed-out follow-up produced `THINKING` with the *previous* turn's
transcript ("start cooking"), and the late transcript was ignored.
Fix (before implementing M1): a current finalised transcript is **mandatory** for THINKING; transcription
gets its own bounded deadline and failure path; only optional speaker evidence may degrade to
`unknown`; clear per-turn evidence at capture start.

## P1 findings that change the design or the M1 contract

| # | Finding | Consequence |
|---|---|---|
| 1 | Same-turn speech resumption admits **stale gate results** — two gate attempts can share one `turn_id`, so an old decode satisfies the identity check | Need a **gate-attempt generation** inside each turn, invalidated on resumption; keep accumulated PCM; guard every async completion |
| 2 | M1 terminates speech at **4 s regardless of Smart Turn**: `SpeechStart` ignored while listening, unconditional abort on `NO_SPEECH_TIMEOUT`, timers not re-armed on resumption; **8 of 10** sentence buffers exceed 4 s even trimmed | Fix the pure reducer now: track onset, cancel no-speech on onset, preserve the absolute cap through pauses, use real `SpeechStart` for follow-ups |
| 3 | **SNR and double-talk estimators invalidate their own gates.** Applying the same SNR formula to the room recording *against itself* yields **25.49 dB** (22.12 dB after removing the contaminated first 2.5 s) | **Withdraw both numeric passes.** Use labelled speech/noise/far-end/overlap intervals and overlapping-speech transcription |
| 4 | The −74.1 dB figure is steady-tone only; **playback onset leaks** — the prompt's peak 10 ms RMS exceeded the owner's speech in **19/30** wake clips and 2/10 sentence clips | Repeat with matched levels, synchronized raw/cancelled capture; measure cold onset, clause boundaries, real Piper speech, self- and owner interruptions |
| 5 | Acoustic readiness can **deadlock at startup**: convergence needs processed reference audio, but the ack is gated on convergence | Separate *linked/usable* from *warmed/barge-in-ready*; define a cold-start path; fail closed on lost links |
| 6 | The **7× STT comparison is unfair** — only whisper was trimmed, 2 threads vs the design's 1, references not audited. Common full-input comparison is **6 % vs 27 %** | Adopt `base.en` *provisionally*; paired comparison, audited references, production thread settings, latency percentiles |
| 7 | **S4 omits** Silero, Smart Turn, CAM++, DSP, embedding, display, FastAPI, motion mixing, INA260; recognition and spotting ran serially on prerecorded audio; `free -m` is system memory; load average cannot prove a free core | Mark S4 **failed/incomplete**; rerun against the full defined workload with per-process/per-core data and thermal equilibrium |
| 8 | **RT comparison confounded** — different workloads, durations, privileges; 4000 vs 3000 frames; the first harness silently retries without RT; second omits Piper/KWS/playback | Reject the causal conclusion. Overruns are **68.3 % vs 1.3 %** — my "96 %" was wrong arithmetic. Repeat interleaved A/B with identical workers |
| 9 | **TTS abort never exercised** — Piper wrote WAV files; no synthesized audio entered the tested playback path; zero measured interruptions | Requires an M2 cancellation spike on the real worker and stream |
| 10 | **Reset recovery tested too narrowly** — AI checked only after zeroing; cannot show corruption of every channel, detection *before* an unsafe write, or recovery of a live pose; `0x70` mask, MODE2 faults, per-channel fallback untested | Repeat with distinct pre-existing state and live poses; correct the design's reset-state description |
| 11 | **Servo baseline is artificial** — the Adafruit driver writes register *pairs*, so 40 individual byte writes is not the predecessor's method; and the 3.12 µs "continuity" is **pre-quantisation**: of 120 transitions, **78 produce no register change** and **42 produce one 4.88 µs tick** | Accept burst feasibility only; the predecessor-vs-new smoothness comparison has not been made; S2 has **not** resolved the Rust profiling gate |
| 12 | **INA260 uncalibrated** — sampling every 5th frame is **10 Hz not 20 Hz**; signed readings treated as unsigned; one unloaded arm says nothing about multi-joint motion, start-up peaks or sag | Staged D10 review before powered multi-joint work; verify arms-first stop |
| 13 | **Armed-window MVP has no reducer protocol** — no armed state, expiry event, arm identity or duplicate suppression; a detection can restart the ack or interrupt an active turn; the formal S5 gate still demands the retired openWakeWord route | Make tap sufficient to start a turn; phrase recognition inside that turn is a bounded input with expiry; rewrite the S5 and M2 gates |
| 14 | **S5 shipping gate unproven** — 6/6 is dev evidence; the 180 randomised windows reuse the same recordings; the old zero-FA result came from a detector that couldn't recognise the phrase. Reproduced 48/720; **27/60 and 18/60** at 10 dB | Optional armed-window prototype only; define false activations per armed window, fresh-session recall, command preservation |
| 15 | **Privileges verified in the wrong context** — login-shell limits do not establish the user manager's effective limits; §14.1 still assumes a nonexistent `tars` account; §10.3 still demands `User=tars` ownership | Parameterise the account as `stefano`; verify FIFO 75 and `mlockall` inside the actual units after unattended boot |
| 16 | **S3 has three open measurements**, not one: end-to-end transcript latency, endpoint behaviour, and **CAM++ speaker gating** (short answers, mismatch, late verdicts) | Schedule S3 first in M2 |

## P2

- **Wake-word throughput measured on oddly cheap input**: the candidate filter rejects all but **0.68 %** of alignments on the quiet room file but **62.6 %** on the owner's speech, so 122× is a quiet-file benchmark. Measure on speech under load, with wall-clock detection latency.
- **Independence limitation**: Astra authored the S5 prototype, so it cannot independently validate its own detector. A separate reviewer should freeze the implementation and test genuinely unseen sessions.

## What this means procedurally

The pattern across this session is consistent: **the measurement harness, not the system, produced every
wrong number** — 0 % confusers, 1600 FA/hour, 96 % overrun, 122× realtime, "nothing can move". Astra
caught each one by re-running against the same files. The spikes are still worth having; the lesson is
that no spike number counts until something other than its author has reproduced it.
