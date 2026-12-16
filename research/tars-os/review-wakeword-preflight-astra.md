# Astra pre-flight review — wake-word training (attempt 2 plan)

Verdict: **NO-GO on the full run as proposed.** Authorise only a bounded 4-way pilot first.

## P0 findings (all empirically demonstrated by Astra, not theorised)

### P0-1 — The classifier learned WHERE speech sits in the window, not the phrase
Same LibriSpeech audio, moved within the 2 s window, at threshold 0.5:

| Speech starts at | batch embedding fires | runtime fires |
|---|---:|---:|
| 0.0 s | 0/120 | 0/120 |
| 1.0 s | 84/120 | 63/120 |

Cause: positives were built **right-aligned with leading silence**; negatives started immediately.
357 of 400 LibriSpeech clips exceed 2 s after trimming, so `place()` truncated them to offset 0.
The flatten-MLP shortcut is "late speech in window = wake word".

### P0-2 — My evaluator manufactured most of the false accepts
`evaluate2.py` reset the model per clip. openWakeWord initialises feature history with **random
audio** and mel history with **ones**, and suppresses only the first five predictions. With 2 s of
real room pre-roll and continuous replay:

| Set | my number | corrected |
|---|---|---|
| owner negatives | 9/10 fire | **2/10** |
| TARS-voice negatives | 13/20 | **2/20** |
| LibriSpeech | 109/120 | **43/120** |

The 179.95 s room replay produced **one contiguous event** (10 frames, 2.00–2.72 s), not 1600/hour.
Overlapping 1 s hops inflated it further.

### P0-3 — The model never learned the complete phrase
Fresh in-memory probes through the warmed runtime, all TARS Piper renditions: **"Hey", "TARS",
"Hey cars", "Hey stars", "Hey Tom", "Hey Siri", "Hey guys", "The lights are on"** — every one fired
at ≈1.0. Replacing the first 2.05 s of each held-out owner clip with room tone **still gave 6/6 hits**.
It is firing on the tail, not the words. My "100 % held-out recall" was meaningless.

### P0-4 — Frontend is fine; do not rip it out
A 2 s clip yields 197 mel frames; batch uses 16 windows from index 0, runtime uses the last 196
(10 ms alignment difference). Removing the first 160 samples aligned them: **0/240 disagreements**,
max score delta < 2e-6. Keep `AudioFeatures`; just align endpoints when comparing, and prefer
features captured from continuous runtime replay.

### P0-5 — Validation and evaluation were contaminated
All 292 validation-positive windows have siblings in training; every evaluated negative source also
appears in the builder; the 400 LibriSpeech files are only **7 speakers**; both room-noise files are
byte-identical; `aug_noise()` always takes the START of the noise recording — and **99.8 % of the
first two seconds' energy sits in its final half-second**.

## P1 findings

- **Negative scarcity is real but ranks third**, behind the placement shortcut and missing phonetic
  confusers. Ranked: (1) placement/padding, (2) short + confusable negatives, (3) diversity,
  (4) synthetic-speaker artefacts, (5) frontend on silence, (6) overfitting/optimisation, (7) imbalance.
- **Wrong phrases are in the positive set.** `gen_pos.sh` included "Hey there TARS" and "Oi TARS";
  spot transcription of generated samples returned "Hey there TARS". Also **`build_dataset.py` never
  reads `pos_tars_generated/`** — the 960 generated clips were never trained on at all.
- **Use a custom trainer, borrow upstream behaviour:** 32–64 unit **LayerNorm** MLP, logits BCE,
  Adam 1e-4…3e-4, batches of **32 positives + 32 matched confusers + 128 diverse negatives**,
  memory-mapped ACAV converted per-batch to float32, keep the Sigmoid export, select checkpoints by
  **independent streaming** evaluation. (Upstream `train.py` has its own bug: `best_val_fp` stays 1000,
  so its negative-weight escalation is unreliable.)
- **Hard-negative mining needs protection:** mine 250 k–1 M fresh rows, keep 2 k–5 k deduplicated,
  review local audio by ear, 10–25 % of later negative batches, max 2 rounds, never mine val/test.
- **Self-voice contradiction:** clean TARS positives train recognition of a voice the deployed detector
  should rarely hear directly. −74.1 dB was measured on steady tone, NOT on playback onset, clipping,
  acoustic change, cancellation recovery, or simultaneous speech. Must measure self-wakes during
  scripted playback, and owner recall *while* the robot speaks.
- **Use anti-aliased 48→16 kHz conversion** in both training and deployment; my `np.interp` resampling
  aliases.
- **Shipping gates were statistically empty.** Zero events in 3 min ⇒ 95 % Poisson upper bound ≈ 60/h.
  6/6 recall ⇒ 95 % lower bound only 61 %. Requirements: ≥95 % quiet recall, ≥90 % noisy and
  double-talk recall, ≤0.1 unintended wakes/hour household target; ≥100 independent utterances per
  condition; ≈30 h negative exposure with zero events for 0.1/h confidence (≥3 h just for the 1/h gate).

## Authorised next step (Astra's words)

> "Authorise only the four-way, source-disjoint pilot comparing matched versus original window
> construction and small versus expanded negative sampling, using continuous warmed runtime
> evaluation."

Fixed budget, identical seeds, source-disjoint eval:
- window construction: **original** vs **matched** (same offsets/padding/background distribution)
- negatives: **local only** vs **local + 25 k sampled ACAV**

Compare: recall, confuser rejection, continuous negative event count.
