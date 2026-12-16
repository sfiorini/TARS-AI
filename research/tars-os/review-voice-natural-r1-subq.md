# Voice natural DSP profile — round 1, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `d4e9d99..bc4920f`. **SIGN-OFF: APPROVED** with P2/P3 findings (no P0/P1):
- P2 ack cache ignores DSP profile; P2 active DSP profile/config not logged; P2 Pi loudness evidence not
  archived in repo (orchestrator archived scripts+JSON in `research/tars-os/voice-natural/`); P2
  out-of-band clips unnamed / gate clause; P3 number disagreement (-16.27 vs -16.28; raw median),
  softclip_param validation (0.005 passes but ffmpeg rejects), error messages always say
  `tars_dsp.toml:`, tests depend on ambient TARS_DSP_PROFILE/TARS_DSP_CONFIG, availability comment
  contradicts listing, band-count fractions ambiguous + Pi suite count missing in STATE, docs/unit
  drift (TARS_DSP_CONFIG default, switch shadows, stale ack), "no dynamics processing" overstates,
  reserve profile-blind docstring, deployment.md scope note.
