# S1 evidence — measured on the robot, 2026-12-13

Host: `tars` (192.168.254.156, tailnet name offline 13 d) · Raspberry Pi 5 Model B Rev 1.1 · 8 GB
OS: Debian GNU/Linux 13 (trixie) · kernel 6.18.65+rpt-rpi-2712 · PipeWire 1.4.2 · WirePlumber present
Audio: single USB dongle — **JMTek `0c76:1203` "USB PnP Audio Device"** (card 2), mono, 48 kHz
Camera: `ov5647` (Pi Camera v1)

## Why this took four steps instead of one

Three defects stacked, and only the third is the one the design predicted:

1. **`pactl` is not installed.** The S1 plan's commands assumed `pipewire-pulse`'s CLI. On this box only
   `pw-cli` / `pw-dump` / `pw-link` / `wpctl` / `pw-record` / `pw-play` exist. The plan is corrected.
2. **The USB device produced no PipeWire Nodes at all.** `wpctl status` showed the device under
   *Devices* but `Sinks:` and `Sources:` were **both empty** — ACP enumerated zero usable profiles for
   this cheap dongle (`api.alsa.use-acp = true`, `api.acp.auto-profile = false`). Fixed with a
   WirePlumber drop-in setting `api.alsa.use-acp = false`, which yields plain ALSA-PCM nodes.
3. **The echo canceller named its nodes but never bound them.** The predecessor's
   `/etc/pipewire/pipewire.conf.d/echo-cancel.conf` created `echo_cancel_source`/`sink` with **no
   `target.object`**, so it relied on default-node fallback. Combined with (2) it had *no reference
   signal at all*. `pw-link -l` was completely empty before the fix.

Note the compounding: the app opened raw ALSA *and* the canceller was unbound *and* the device had no
nodes. Any one alone would have produced the observed symptoms.

## Fixes applied (all reversible)

| Change | Where | Reversal |
|---|---|---|
| `api.alsa.use-acp = false` for the USB card | `~/.config/wireplumber/wireplumber.conf.d/52-tars-usb-audio.conf` | delete the file, restart wireplumber |
| Explicit `target.object` on capture+playback, `priority.session = 3000`, tuned `aec.args` | `/etc/pipewire/pipewire.conf.d/echo-cancel.conf` | `cp .bak.20261213-181409` back, restart pipewire |

Backup: `/etc/pipewire/pipewire.conf.d/echo-cancel.conf.bak.20261213-181409`

Verified links (this is the check the predecessor never performed):

```
echo_cancel_capture:input_MONO          <- alsa_input.usb-...analog-stereo:capture_FL
echo_cancel_playback:output_MONO        -> alsa_output.usb-...analog-stereo:playback_FL
```

## Measurement 1 — speaker bleed (the go/no-go)

Same speaker, same stimulus (6 s, 300 Hz, 0.7 amplitude, 4 Hz tremolo), same mic, mono 48 kHz.
"RAW" = raw ALSA mic + raw speaker (today's behaviour). "AEC" = `echo_cancel_source` +
`echo_cancel_sink`. Analysis window = steady playback (t=2.0–6.5 s).

| Run | Pass | Bleed RMS | Peak | Clipped | Tail (after playback) |
|---|---|---|---|---|---|
| 1 | RAW | **0.74529** | 1.000 | 10.03 % | 0.01627 |
| 1 | AEC | **0.00046** | 0.446 | 0.00 % | 0.00104 |
| 2 (explicit target) | RAW | **0.81649** | 1.000 | 18.56 % | 0.01468 |
| 2 (explicit target) | AEC | **0.00016** | 0.074 | 0.00 % | 0.00091 |

**Reduction: −64.1 dB (default-node binding) → −74.1 dB (explicit target).**

The explicit target also removed a startup transient: peak fell from 0.446 to 0.074, because the
filter is attached before playback rather than lazily resolving the default node.

This reproduces the design's headline claim exactly — the predecessor's bleed really was 0.65–0.80 of
full scale with 10 % of samples clipped — and shows it is almost entirely removable in software.

## Measurement 2 — cost

| Metric | Value | S1 gate | Result |
|---|---|---|---|
| `pipewire` CPU during AEC + playback | **4.6 % of one core** (1.2 % of total) | ≤ 8 % | **PASS** |
| SoC temperature, 30 s sustained | 67.0 → 68.6 °C | < 75 °C | **PASS** |
| `vcgencmd get_throttled` before/after | `0x0` / `0x0` | no throttle | **PASS** |
| Residual at sink volume 0.80 | RMS 0.000409 | — | stable |
| Residual at sink volume 1.00 | RMS 0.000434 | — | **stable at full volume** |

The volume robustness matters: a canceller that degrades when the robot speaks loudly is useless,
because loud is the case that leaked.

## Gate status

| Gate | Target | Measured | Verdict |
|---|---|---|---|
| Bleed reduction | ≥ 20 dB | **−74.1 dB** | **PASS** (3.7× margin in dB) |
| Clipping eliminated | 0 % | 0.00 % (from 18.6 %) | **PASS** |
| Residual echo (steady playback) | ≤ 0.018 (−35 dBFS) | **0.00016 (−76 dBFS)** | **PASS** |
| AEC3 CPU @ 48 kHz | ≤ 8 % of a core | 4.6 % | **PASS** |
| Thermal | < 75 °C | 68.6 °C | **PASS** |
| KWS false-reject / false-accept | ≤ 2/40 · ≤ 1/h | **not measured** | **OPEN** |
| Owner SNR post-AEC | ≥ 8 dB | **not measured** | **OPEN** |
| Double-talk WER | ≤ 20 % | **not measured** | **OPEN** |

The three open gates all require a **human voice** near the robot: speaking over it, saying
"Hey TARS" forty times, and reading ten sentences. They cannot be produced by a synthetic stimulus
played from the robot's own speaker, because that is self-speech, not double-talk.

## What this changes in the design

- **§4.4 / §5.1 stand as written.** The ≤400 ms barge-in budget is now plausible rather than hopeful,
  because the post-AEC residual is 60+ dB below the owner's likely speech level.
- **A pre-flight check must be added to `tars-doctor`:** assert that `pw-link -l` actually shows the
  two edges, and that the USB card produced sink/source nodes. Both were silently false here.
- **A new failure mode to document:** cheap USB dongles can enumerate as a Device with zero Nodes
  under ACP. The `api.alsa.use-acp = false` drop-in is the fix and should ship as a supported
  configuration, not a workaround buried in a spike.
- **Single-device audio is easier than assumed.** Because mic and speaker share one USB clock, there
  is no mic/speaker drift, which is what the design's `delay_agnostic` hedge was for. It stays
  enabled — it costs nothing — but AEC here is a best case.

---

## Follow-up: the default node silently reverted (2026-12-13, later)

After the first PipeWire restart with explicit targets, `@DEFAULT_AUDIO_SOURCE@` resolved to
**`alsa_input.usb-…`** — the raw, un-cancelled microphone — not `echo_cancel_source`. Nothing
complained; the graph had 4 correct links and the canceller worked when addressed directly.

This is the same class of defect as the original bug, one layer up: **an app that opens the default
source gets un-cancelled audio while every health check passes.**

Fix and proof:
- `priority.session = 5000` on `echo_cancel_source`/`sink` (raised from 3000 so election beats the
  raw card regardless of saved state).
- `wpctl set-default <id>` for both, which persists in `~/.local/state/wireplumber/default-nodes`.
- **Verified after a full `systemctl --user restart pipewire pipewire-pulse wireplumber`:** defaults
  still resolve to `echo_cancel_source` / `echo_cancel_sink`, 4 links intact.

### Mandatory check for `tars-doctor` (new requirement)

```
default_source == "echo_cancel_source"   AND
default_sink   == "echo_cancel_sink"     AND
pw-link -l shows both edges              AND
the USB card produced sink+source nodes (Task 0)
```

All four were false at some point today while the system looked healthy. Any one of them silently
defeats echo cancellation, and none of them is visible from "is PipeWire running?".

## Harness defects found in the first human session (both mine, not the system's)

1. **Capture started after the prompt.** `pw-record` needs ~0.5–1 s to connect, so 17 of 20
   "Hey TARS" clips contained no voiced audio (`voiced < 3 % of frames`). The resulting
   100 % false-reject rate measured the harness, not the KWS.
   *Fix:* start capture **1.5 s before** the first beep and record one continuous file per phase —
   which is also how a streaming KWS actually runs.
2. **Sentences were dictated by espeak.** The owner reported the prompts were "very robotic" and
   several were unintelligible, so the 81 % WER measured espeak→human→ASR, not ASR accuracy.
   *Fix:* sentences are presented as **text on screen**; the reference transcript is then the
   ground truth by construction.

### Gates that remain OPEN

| Gate | Why it is still open |
|---|---|
| KWS false-reject (quiet + noisy) | first attempt produced no speech in the clips |
| ASR WER on the owner's voice | first attempt used espeak-dictated ground truth |

Everything else passed: bleed −74.1 dB, double-talk residual −66.6 dBFS, post-AEC SNR 24.4 dB,
0 false-accepts/hour, AEC 4.6 % of one core, 68.6 °C, no throttling.

**Note for the design:** the owner is an Italian speaker reading English. If WER stays high with
correct ground truth, that is an **accent-robustness** result, not a bug — and it would argue for
evaluating Parakeet / whisper-based STT earlier than Phase 2 despite the RAM cost.

---

## CRITICAL FINDING: the researched KWS engine cannot spot "Hey TARS"

Measured with `sherpa-onnx-kws-zipformer-gigaspeech-3.3M` (the model R2/R5 recommended as
*primary*), espeak-synthesised phrases, 16 kHz, `keywords_score=1.0`, thresholds 0.05/0.10/0.15:

| Phrase | Tokenisation | Detected at any threshold |
|---|---|---|
| `hello world` | `▁HE LL O ▁WORLD` | **yes** (all three) |
| `hey google` | `▁HE Y ▁GO O G LE` | **yes** (all three) |
| `hey siri` | `▁HE Y ▁S I RI` | **no** |
| **`hey tars`** | `▁HE Y ▁T AR S` | **NO** |
| `tars` | `▁T AR S` | **no** |

**Diagnosis.** The pipeline is correct: the model loads, resamples, and fires on `HEY <common word>`.
It fails on `siri` and `tars` because both are rare or absent in GigaSpeech. The vocabulary has only
**500 BPE tokens** and no `▁HEY`, `▁TAR`, `▁R`, or `▁RS`, so the keyword must be spelled in
letter-level pieces, which the model has almost certainly never seen as a path. Tokenisation was
verified against the model's own `bpe.model` (`['▁HE','Y','▁T','AR','S']`), so this is not a
tokenisation error.

**Also learned:** the per-line `:score #threshold` in a keywords file overrides the API arguments, and
the usable operating point is **≤0.10**, not the 0.25 used in the first sweep.

### Consequence for the design (this overrides §5.4 of the design doc)

`sherpa-onnx KWS` must be **demoted from primary to unusable-for-this-phrase**. The plan's wake-word
options become:

1. **openWakeWord with a custom-trained head** (MIT code; bundled heads are CC-BY-NC-SA so only a
   custom head can ship). Train on synthetic "Hey TARS" plus hard negatives. This was already listed
   as the fallback and is now the **only off-the-shelf route that can produce this phrase**.
2. **Choose a different wake phrase** that is in-distribution (e.g. "hey computer", "hey jarvis" —
   must be verified the same way). Rejected on product grounds: the robot is TARS.
3. **Fine-tune a KWS model** on synthetic "Hey TARS" data (larger effort than (1)).

This is a **Phase 0 task, not Phase 2**: the wake word is the entry point to every interaction, and the
predecessor's flakiest behaviour was wake detection. It cannot be deferred to polish.

### What this does NOT change

Every AEC gate passed, and they were the ones the design called the go/no-go:
bleed −74.1 dB, double-talk residual −66.6 dBFS, post-AEC SNR 24.4 dB, 0 false-accepts/hour,
AEC 4.6 % of one core, 68.6 °C, no throttling. Barge-in remains viable.

---

## STT selection, measured on the owner's voice (session3)

Ten sentences read by the owner (Italian speaker, English text), recorded from the **AEC'd** source,
48 kHz mono, decoded on the Pi 5 with 2 threads, int8 models. Reference = the exact text he read.

| Engine | Input | mean WER | median | ms/clip |
|---|---|---|---|---|
| sherpa Zipformer **streaming** int8 (design default until now) | full 8.0 s | **27 %** | 29 % | 861 |
| whisper tiny.en int8 | full | 15 % | — | 810 |
| whisper tiny.en int8 | VAD-trimmed 4.8 s | **9 %** | — | **650** |
| whisper base.en int8 | full | 6 % | 0 % | 1500 |
| whisper base.en int8 | VAD-trimmed | **4 %** | 0 % | **1233** |
| whisper small.en int8 | full | 4 % | 0 % | 4778 |

**Post-AEC SNR on those clips: 27.2 dB.** The acoustics are not the problem; the streaming model is.

### Error pattern that identified the cause

Common-word sentences scored 0–9 % (`s_01` 0 %, `s_04` 9 %, `s_06` 7 %). Failures were concentrated
where a word begins with a consonant the model has little evidence for, and in domain vocabulary:

| Reference | Streaming output |
|---|---|
| Turn on the kitchen lights | **GOURNON** the kitchen lights |
| Play the news headlines | **LAY** the news head lines |
| Set a timer for twelve minutes … warn me | **SOMETIMER** for twelve minutes … **WARM** me |
| Who came to the front door | **RECURRING** to the farm door |
| echo cancellation | **A COCONSOLATION AQUALIDA'S** |
| battery level of the robot | **GIRL MATRIE LEVEL ON THE ROBU RHIN** |

That is a small streaming model meeting an accent and out-of-domain nouns — not a signal defect.

### Decision

**Default STT becomes whisper `base.en` int8, batch, on a VAD-trimmed buffer.** 4 % vs 27 % is a 7×
error reduction and the single largest quality improvement available on this hardware.
`tiny.en` trimmed (9 % / 650 ms) is the low-latency option.

Cost: transcripts are no longer streamed — text appears at end-of-speech — and end-of-speech →
first-audio becomes **≈2.0–2.2 s** (base.en) instead of the previously modelled ≈1.2–1.6 s. The
wake acknowledgement now has more waiting to cover, which is exactly why it is a cached clip.

**VAD trimming is mandatory, not an optimisation:** it removes ~270 ms *and* improves accuracy by
2 pp, because whisper pads every utterance into a 30 s window.

### Also worth recording

- `faster-whisper` (CTranslate2) is the obvious next benchmark if `base.en` latency hurts; it is the
  same model family with a faster runtime.
- whisper word timestamps, not the streaming engine's token timestamps, are now the input to
  Phase-2 word-aligned gestures. MVP already uses clause onset + RMS (§8.5), so nothing breaks.
- The owner's Italian accent is a *permanent* property of this robot. Any future STT change must be
  re-measured on these ten clips before adoption, not chosen from LibriSpeech numbers.

---

## S5 wake-word attempt 1 — negative, and instructive

Built a custom "Hey TARS" classifier on openWakeWord's embedding features (melspec → 96-dim
embedding → 2 s window = `(16,96)` → small MLP → ONNX with Sigmoid).

**Data:** 30 real owner recordings (24 train / 6 held out), 102 synthetic clips from the **real
TARS Piper voice** (`character/TARS/voice/TARS.onnx`) across 6 phrase variants × 5 length-scales ×
3 noise-scales, plus 10 owner sentences, 20 TARS-voice sentences, 30 other-TTS clips, 400
LibriSpeech utterances and the robot's 3-minute room recording. 1800 positive / 699 negative windows.

**Result: the model detects the phrase and rejects nothing.**

| Set | Fire rate at 0.5 |
|---|---|
| owner clips, **held out** (w_24–w_29) | 100 % |
| TARS Piper voice, phrase | 100 % |
| TARS Piper voice, other text | **75 %** |
| owner's other sentences | **90 %** |
| other synthetic voices | **50 %** |
| LibriSpeech human speech | **90 %** |
| room noise | **≈1600 false accepts/hour** |

Validation loss was 0.0000 — because the validation split contained augmented copies of the same
source clips. That is a data-split leak, and it is why the val curve looked perfect while the model
was useless.

### Two measurement traps worth remembering

1. **Evaluate through the runtime, not a shortcut.** My first evaluator embedded the whole 2 s clip
   in one call and read raw logits, reporting 0/6 recall — a false negative. Through
   `openwakeword.Model` with 80 ms sliding frames the same clips scored a clean 100 %. A wake-word
   model must be measured the way it will be run.
2. **Raw logits vs probabilities.** The runtime does not apply a sigmoid to a custom model, so the
   exported graph must contain one. Without it, thresholds are meaningless and everything "passes".

### What the failure actually says

The positive side works: it generalises to unseen real recordings **and** to the robot's own voice.
The defect is discrimination — 699 negatives cannot teach "not the phrase" against 1800 positives,
and room noise firing at 1600/hour is a calibration collapse, not a marginal miss.

**Therefore the fix is a negative-data problem, not a "record more wake words" problem.**
The proper pipeline is openWakeWord's own trainer with:
- ~2000+ synthetic positives generated from `TARS.onnx` (cheap, automatable on the Pi), and
- a large diverse negative corpus (~2000 h via openWakeWord's precomputed ACAV100M features), plus
- **hard-negative mining** on the exact confusers here: the owner's own speech and TARS's TTS voice.

That is a scoped task with a known recipe, not a research gamble. Interim options are recorded in
§5.4 of the design: a pretrained in-distribution phrase (`hey_jarvis`) works today with zero training.

---

## S5 wake-word — attempt 2 (post-Astra pilot): also negative, and why I stopped

Astra's pre-flight review (see `review-wakeword-preflight-astra.md`) found attempt 1 was invalidated by
**four** independent defects, not one. All were fixed before the pilot:

| Defect | Fix applied |
|---|---|
| Positives right-aligned, negatives left-aligned → model learned *where* speech sits | matched window construction (same offset/gain/background distribution for both classes) |
| Evaluator reset the model per clip (random initial feature history), overlapping hops | continuous replay, 2 s warm-up, distinct-event counting |
| Validation/eval contaminated by augmented siblings of the same sources | source-disjoint splits (held-out recordings, not held-out augmentations) |
| `np.interp` resampling aliases | `scipy.signal.resample_poly` |
| 960 generated positives were **never read** by the builder; "Hey there TARS"/"Oi TARS" were being trained as positives | regenerated 600 from a manifest, exact realisations only |

Pilot: 4 configurations (matched/orig × local/ACAV 25 k), identical seeds, 600 steps,
LayerNorm MLP, batches 32 pos + 128 neg, sigmoid export, continuous-runtime evaluation.

**Result: all four unusable, and not the same way as attempt 1.**

| Config | held-out real | TARS voice saying phrase | confusers | LibriSpeech | room noise |
|---|---|---|---|---|---|
| orig + local | 100 % fire | 0 % | 0 % | 0 % | 1 contiguous event / 3 min |
| orig + acav | 100 % fire | 0 % | 0 % | 0 % | same |
| matched + local | 100 % fire | 0 % | 0 % | 0.8 % | same |
| matched + acav | 100 % fire | 0 % | 0 % | 0.8 % | same |

That table *looks* good and is not. Three probes destroy it:

1. **Pure room noise scores 0.801** — above the 0.5 threshold, identical across clips and cut points,
   so the trigger is the noise texture itself. The "1 event / 3 min" is one contiguous false accept,
   not one isolated blip.
2. **Muting everything before 2.6 s / 2.9 s / 3.2 s does not change the score at all** (0.801 each
   time), so the detection is not driven by the phrase.
3. **The TARS Piper voice saying "Hey TARS" scores 0.000** while the owner's real recordings score
   0.93–0.94. The model is speaker-specific to the owner's recording conditions and not learning the
   words.

**Verdict: the custom-training route is not converging with this data.** Three attempts, three
different shortcuts learned. The common factor is the dataset, not the trainer: **one real speaker,
one synthetic voice, one room, one microphone, and a room-noise recording that itself triggers the
model.** More negatives and matched windows did not fix it because the classes remain separable by
non-phonetic cues (recording channel, room tone).

Conclusion recorded for the design: "Hey TARS" needs either a genuine multi-speaker, multi-session,
multi-room dataset (a scoped project, not an afternoon), or the robot ships with a pretrained
in-distribution phrase while that work is done properly.

---

# CORRECTIONS — Astra's data audit refuted three of my claims

Superseded: all S5 statements above that rely on (a) the room-noise file being clean,
(b) "TARS voice scores 0.000", (c) the conclusion that the task is unachievable with this data.
Full audit: `data/pilot/astra/` in the wakeword workspace; review record in this directory.

## Retraction 1 — the "false accept on room noise" was a real wake phrase

`data/neg_noise/p3_noise_full.wav` is **not** 180 s of silence. It contains a discrete two-syllable
speech-like event at **1.4–2.5 s carrying 80.94 % of the recording's total energy**, with harmonic
structure, changing pitch and an inter-syllable gap. It is almost certainly the owner speaking during
the "say nothing for three minutes" phase.

Consequences:
- "pure room noise scores 0.801" → **wrong**. Replacing the event with quiet room audio gives
  **0.0726**. The 0.801 was the detector correctly finding a phrase.
- "≈1600 false accepts/hour" → **withdrawn entirely**. Replayed continuously, the file crosses 0.5 for
  exactly **two consecutive frames** at 2.00 s and 2.08 s — one event, in one place, caused by speech.
- My "the model fires on room texture" claim: **false**. Digital silence scored 0.059; quiet room
  audio scored 0.073.

## Retraction 2 — "Piper scores 0.000" was my evaluator discarding the clip

`pilot.py` skipped the first 2 s of every input as warm-up **without any preceding context**. Synthetic
clips are only 1.0–1.5 s long, so the entire clip was discarded and 0.000 was just the initial value of
`best`. Every "0 %" in the pilot table for confusers, TARS voice and LibriSpeech is **an artefact of my
own harness**, not a property of the models.

Corrected replay (matched + ACAV, threshold 0.5): Piper exact phrase **100/100 fire**, Piper
confusers **37/39 fire**, LibriSpeech 4/120. So the pilot models are *worse* than I reported — they
fire on the confusers — but for a completely different reason than I claimed.

## Retraction 3 — the task is achievable with these files

Astra built a working **owner-specific** detector from the same 30 recordings, saving nothing else:

- 16 kHz anti-aliased, 30 ms frames / 10 ms hop, 32 log-mel bands
- normalised temporal template searched over 11 durations (480–880 ms)
- two independently trained logistic classifiers, one per word region, both required to pass on the
  same alignment
- two consecutive qualifying steps, 1 s cooldown, **44,732-byte** model

| Test | Result |
|---|---|
| held-out owner originals | **6/6** |
| held-out, prompt removed | 6/6 |
| "Hey" spliced with "TARS" from a different recording | **30/30** |
| same splices, reversed word order | **0/30** |
| owner's ordinary sentences | 0/3 |
| Piper confusers / ordinary Piper | 0/39 · 0/30 |
| LibriSpeech | 0/400 |
| uncontaminated room | **0 events** |

Independently reproduced by me: `spot.py` fires on all six held-out clips (2.33–2.59 s), is silent on
the owner's ordinary sentences and on Piper confusers, and fires once on the contaminated room file —
i.e. on the phrase inside it.

**Its limitations, stated plainly:** it is trained on one speaker and one session; it rejects the TARS
Piper voice entirely (by construction); and in stress tests, unrelated speech followed by "TARS"
produced **48/720** false accepts. Six held-out successes give a 95 % recall lower bound of only
**60.7 %**. That is a promising baseline, not a shipping detector.

## The four pilot heads are rejected

Ablation on the owner's own audio, through the best pilot model:

| Intervention | Fires |
|---|---|
| original recordings | 30/30 |
| phrase removed | **0/30** |
| **isolated "TARS"** | **30/30** |
| words reversed | **30/30** |
| waveform played backwards | **29/30** |
| isolated "Hey" | 23/30 |
| pre-roll alone / tail alone | 0/30 |

They detect a word-shaped fragment, not the phrase. Requiring two consecutive frames does not help.
Retired.

## Where S5 actually lands

- **Astra's prototype is the new baseline** (`data/pilot/astra/spot.py` + `spot.npz`), to be ported and
  re-evaluated on the robot.
- **MVP entry point: touch-to-talk**, with the custom detector available inside an **armed window**
  (~3 s) after a touch. Astra's stress tests support this: 180/180 detections in randomised 3 s armed
  windows, 60/60 at 20 dB SNR, 0/720 false accepts for "Hey" + unrelated speech.
- **Always-on is not justified by the evidence yet.** Requirements before that: ≥100 independent owner
  attempts per condition across sessions, 100–200 natural owner confusers (especially other words
  before "TARS"), and ≈30 h representative negative exposure for a zero-event 0.1/h gate.
- **The phrase "Hey TARS" is preserved.** Nothing has to be renamed.

## Process lessons (the reason this section exists)

1. **Never label a recording "silence" without measuring it.** One contaminated file invalidated my
   central false-accept metric for an entire attempt.
2. **A timing-based evaluator will silently drop short clips.** Assert that every test utterance
   received scored frames before reporting a rate.
3. **Ablate before concluding.** "Isolated TARS / reversed order / backwards" would have exposed the
   pilot heads' real behaviour in minutes; I never ran it.

## S5 on-device verification (Astra's prototype, ported to the Pi 5)

| Metric | Value |
|---|---|
| Held-out owner clips (w_24–w_29) | **6/6 detected**, at 2.33–2.59 s |
| Owner's ordinary sentences | no events |
| Contaminated room file | 1 event (the phrase inside it) — correctly found |
| Continuous throughput | **RTF 0.008 ≈ 122× realtime** (1.5 s wall for 180 s audio) |
| CPU | 2.5 s user for 180 s audio |
| Resident memory | **147 MB** (includes Python + SciPy import) |
| Marginal cost per 3 s window | ~25 ms |
| SoC temperature after the run | 64.2 °C, no active throttle |

`vcgencmd get_throttled` reported `0xe0000` — bits 17/18/19, i.e. **historical** frequency-capping and
soft-temp-limit *have occurred since boot* (during earlier model experiments); the current-state bits
(0–3) are clear. Recorded so it is not mistaken for a new fault.

This makes the 3 s armed-window entry point comfortably affordable: ~25 ms of work per window against a
3 s budget, at 147 MB — a rounding error next to whisper `base.en` (~1.2 s, several hundred MB).
