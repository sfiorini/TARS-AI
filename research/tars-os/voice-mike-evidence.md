# Voice default 02 — mike + pitch50 (D16 audition outcome, deployed 2026-12-17 at 70678d1)

Implementation `f70bd28` (iceman-free): `tts.py` `mike` voice (subdir `models/voices/mike`, model
`en_US-mike-medium.onnx`, empty speaker map, manifest `models/piper-mike-medium.sha256` sha256
`6876866e…` onnx / `8c6e0406…` json); defaults `DEFAULT_TTS_VOICE="mike"`, `DEFAULT_DSP_PROFILE="pitch50"`;
`models/tars_dsp_pitch50.toml` = rubberband pitch 0.971532 (2**(-50/1200), formant preserved) → aresample
48000 → alimiter limit 0.98 latency 1; required filters `{rubberband, aresample, alimiter}`; existing
graphs/ack hashes unchanged.

R1 both REJECTED (subq-savant, iceman-contributor): P1 mike URLs `resolve/v1.0.0` 404 (must `main`);
P1 documented drop-in didn't unset stale `TARS_TTS_SPEAKER=0` (single-speaker mike refuses startup);
P2 rsync excludes omit mike/joe; P2 stale default docs + pitch50/rubberband misstated; P2 L23 cited
level-matched r2 renders; P3 docstrings, .gitignore, pitch50 advisory targets, pitch-factor literal,
limitations profile set. Fix commits: `1c9c14c` (URLs → resolve/main + pin note), `84e4e6f` (drop-in
`UnsetEnvironment=TARS_DSP_CONFIG TARS_TTS_SPEAKER`, stale warning, restore snippet), `ab98ec4` (rsync
excludes mike+joe), `54b171b` (deployment/STATE defaults mike+pitch50, pitch50 profile, rubberband rule,
restore), `920c3c5` (.gitignore mike/joe), `a734966` (L23 unnormalized Pi pair, docstrings, pitch50 TOML
measured advisory, derivation test, limitations profile set).

R2 both APPROVED (subq; iceman-contributor): all fixed; one P3 both (pitch50 stage-order sentence in
deployment.md reversed) fixed `ffd2e1e`; PARTIAL status note joe exclusion fixed `70678d1`.

Verified: laptop 1872 passed / 7 skipped, Pi 1876 passed / 3 skipped, mypy strict 31 files, ruff clean;
Pi curl both URLs 200 (onnx 63,221,984 B / json 6,282 B) sha256 match manifest.

Deployed 2026-12-17 at `70678d1`: model fetched to `~/TARS-OS/models/voices/mike` (sha256 verified),
drop-in `tars-tts.service.d/voice-mike.conf` (`TARS_TTS_VOICE=mike`, `TARS_DSP_PROFILE=pitch50`,
`UnsetEnvironment=TARS_DSP_CONFIG TARS_TTS_SPEAKER`; `voice-raw.conf` removed), units copied + restarted.
Ready log: `provider=piper voice=mike speaker_id=None sink=echo_cancel_sink dsp_profile=pitch50
dsp_config=/home/stefano/TARS-OS/models/tars_dsp_pitch50.toml dsp_version=1 dsp_source=profile`; ack
`models/ack-mike-none-cbf333f1.wav`; all units active; state IDLE normal boot_generation 39-…; doctor
8/9 (only PCA9685 MODE1 0o21 after power-loss reset — expected until M6 P4 tars-servo).
