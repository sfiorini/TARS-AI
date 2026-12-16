# Voice raw profile (Astra) — evidence

**Closed:** R1 approved 2/2 (luna APPROVED, subq APPROVED with 4 P3s applied in `2e400f4`).
Commits `1ade3e2` (raw profile + tests), `fe2b220` (docs), `2e400f4` (P3 fixes).
**Deployed 2e400f4** with operator drop-in `~/.config/systemd/user/tars-tts.service.d/voice-raw.conf`
(`TARS_DSP_PROFILE=raw`, `TARS_TTS_SPEAKER=0`; old voice-classic.conf removed); log confirms
`tars-tts ready provider=piper voice=tars speaker_id=0 … dsp_profile=raw
dsp_config=/home/stefano/TARS-OS/models/tars_dsp_raw.toml dsp_version=1 dsp_source=profile`; ack
`ack-tars-0-a8674c7e.wav`; doctor 9/9.

## Root cause
Owner still heard classic (pitch −50 + flanger) as metallic. Astra's historical findings (verify in
`/Users/stefano/Projects/TARS-AI/ai_plan/2026-11-09-tts-streaming/final-transcript.md` and
`2026-11-19-audio-connectivity-server/research/R3-piper-voice.md`): the Nov 9 audition chose **C2
(−150 cents + flanger)** over raw; the later −50 recipe was retuned for `en_US-hfc_male-medium`.
SoX installed Nov 1; Nov 7 fork log `sox FX chain failed (rc=2)` fell back to raw (fixed 53 s later);
Dec configs select Fish Audio, cache has 86 ElevenLabs files; TARS.onnx hashes match; Piper 1.8/1.9
default speaker 0. **Flanger** isolated: moving 4.99–7.98 ms delay + 15.05 dB median spectral ripple
100 Hz–4 kHz (strongest metallic suspect); rubberband vs SoX pitch ~91.9 Hz low waveform r 0.203;
v5 ring ±32 Hz sidebands −21.09 dBc + lowpass −9.50 dB HF (not active in classic).

## Raw profile
`models/tars_dsp_raw.toml` (v1); graph exactly
`aresample=48000,alimiter=limit=0.98:attack=2:release=40:level=0:latency=1`. Resample alone clipped
59/72 archived clips (peak 1.0191) and 6/8 renders → post-resample ceiling (sample-peak, not TP
guarantee). `TARS_DSP_PROFILE=tars|natural|classic|raw`. v5/natural/classic graphs + required-filter
sets + ack hashes byte-identical vs `c049628`. Measurements: archived corpus median −16.57 LUFS before
& after (71 finite clips; one 383 ms below meter window), max TP +0.17→−0.16 dBTP, zero full-scale
samples; 8 fresh raw voices −17.80…−14.91 LUFS max TP −0.17; CLI −16.49 LUFS / −0.17 dBTP. Pi evidence
`voice-raw-v2/` archived (scripts/results; WAVs stay on robot `~/tars-spike/voice-raw-v2/`).

## Audition kit (robot, not committed)
`~/voice-demos/v2/` — 17 WAVs + README + `play.sh` (≤ ~−24 LUFS; `--fixed` −6 dB): raw_sp0..7,
natural_sp0/sp5, classic_sp0, classic_no_flanger_sp0, classic_no_pitch_sp0, sox_raw_sp0,
sox_c2_sp0, tars_sp0/sp5. Owner listens & picks profile/speaker (L23 pending M11 tuning).
