# Voice natural + classic — round 2, antigravity/gemini-4-hydrogen (xhigh)

Scope `bc4920f..04b4153`. **SIGN-OFF: APPROVED** — R1 findings FIXED (ack hash, DSP logging,
validation, wording/numbers, tests); classic profile verified end-to-end on Pi (flanger r=1.0 vs SoX,
pitch spectral r=0.997, limiter 0.708 deviation honest, validation/filters/ack/profile/v5 pin clean).
P3s: classic toml gain rationale misstated factor (measured median ~0 dB, range -1.8..+2.5 dB);
similarity r 0.16 vs 36-clip 0.181; voice-classic not archived; acompressor edge bounds -60.21/36.1236;
minor docstring/test names. Orchestrator applied all in `ed28638` + archive `e1371b86`.
