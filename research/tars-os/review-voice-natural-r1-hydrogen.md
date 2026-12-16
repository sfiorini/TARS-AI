# Voice natural DSP profile — round 1, antigravity/gemini-4-hydrogen (xhigh)

Scope `d4e9d99..bc4920f`. **SIGN-OFF: REJECTED** — 1 P1, 1 P2, 4 P3 (all verified).

## P1
- **Stale `ack-tars-5.wav` served across DSP profile switches.** `default_ack_path(voice, speaker)`
  keys only `models/ack-<voice>-<speaker>.wav`, ignoring DSP profile/config; deployed ack exists from
  v5; documented drop-in switch → ensure_ack loads old ring-modulated clip on every wake/tap.
  Verified files: deployed ack-tars-5.wav (27772 B) vs distinct ack_natural/ack_tars. Fix: key
  default_ack_path by active filtergraph hash (e.g. 8-char sha256 of build_filtergraph(dsp_cfg)):
  `ack-<voice>-<speaker>-<hash8>.wav`; update test + cross-profile ack isolation test; deployment
  filename updated.

## P2
- **tars-tts startup logs omit active DSP profile/config/version** — no log anywhere records
  dsp_profile_name(), resolved config path, or cfg.version; drop-in mistakes unverifiable. Fix:
  include `dsp_profile=%s dsp_config=%s dsp_version=%s` on `tars-tts ready` (and --say/--ack).

## P3
- **Incomplete validation on conditional fields:** custom TARS_DSP_CONFIG can pass load_dsp_config with
  compressor_ratio <1 + makeup !=0 (ffmpeg rejects ratio <1), negative makeup (rejects), NaN in
  eq gains/ratio/makeup, inf pitch/softclip, nonzero softclip outside [0.01,3] (ffmpeg rejects
  param=0 too — 0 sentinel safe). `_fmt(-0.0)` renders "-0". Fix: finite checks + ratio>=1,
  makeup>=0, softclip !=0 → [0.01,3]; normalize -0.0.
- **Measurement/wording:** natural toml offline natural6 says -16.27 vs -16.28 (results.json/STATE/
  deployment/test); "no dynamics processing" → "no compression" (limiter active); mention excluded
  sub-0.4 s -inf clip for 24/29; deployment.md:523 rubberband required note vs natural; tars-tts
  service env comment lists TARS_DSP_CONFIG not TARS_DSP_PROFILE; FfmpegDspChain docstring reserve
  wording.
- **Tests missing:** real-ffmpeg FfmpegDspChain with natural config end-to-end; PiperTtsProvider
  ack-path isolation across profiles; env edge cases (empty/whitespace default, trim, uppercase
  refusal); acompressor retained ratio=1 makeup!=0; NaN validation; main([])==2 on missing/bad TARS_DSP_CONFIG.
- **Process note:** deployment.md edited outside literal file list (deliverable 6) — keep, fix line 541.
