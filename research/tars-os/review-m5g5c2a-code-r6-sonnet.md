# C2a R6 Sonnet

Writing up the round 6 verdict now: both round-5 P2s look closed, with only P3 notes left.

**Round 5 points: all closed**
- **Way back to whisper (P2, both reviewers):** the unit comment and `docs/deployment.md:450-455` now name the installed copy, `daemon-reload && restart` and the log line.
- **Start without the model (Sol's P2, Sonnet's P3):** the checksum now stands before the first `tars-audio` start in the checklist, and the provider-ready log is read afterwards.
- **Memory sentence (Sonnet's P3):** corrected.

**(a) Unit and way back:** right. The unit sets `sherpa-parakeet` once. `audio.py:2975` logs `STT provider ready: <name> lang=en` after a warm load and before `serve_audio`. An `enable --now` on a `Type=notify` unit therefore returns after that line is written.

**(b) Model removal and unnoticed start:** the documented `--delete` rsyncs exclude the model directory. The checksum file has bare names, so running it from inside the model directory is correct.

**(d) Older test:** it now requires the exact single line, which is stricter than before and hides nothing.

**Findings (none block)**

**[P3] The checksum wording also covers the way back to whisper.** See `deploy/systemd/tars-audio.service:67-68`, `docs/deployment.md:445-446` and `:293-295`.
- **Case:** the Parakeet model is damaged or missing and the owner wants whisper back.
- **Wrong result:** "must pass its checksum before any restart" and "before every start or restart" tell them not to restart, although whisper does not need that model.
- **Fix:** say "before any start or restart with `sherpa-parakeet`".

**[P3] A failed checksum does not stop the pasted block.** See `docs/deployment.md:232-236`.
- **Case:** the whole code block is pasted and `sha256sum` fails.
- **Wrong result:** `enable --now tars-audio` still runs. It is not silent, because the FAILED output shows and the grep prints nothing.
- **Fix:** chain it, `(cd <model dir> && sha256sum -c ../parakeet-tdt-0.6b-v3.sha256) && systemctl --user enable --now tars-audio.service`, and adjust the test's strings if needed.

**[P3] The STT section intro is out of date.** `docs/deployment.md`, under "## STT (M2 P2)", still says `tars-audio` transcribes with whisper `base.en`. The installed unit now uses Parakeet. Add "by default in code; the unit sets `sherpa-parakeet`".

**Note for the orchestrator (not a finding against this commit)**
- **Deploy recipe:** `docs/STATE.md` §5 still copies the units and restarts `tars-audio` with no checksum check or log check. It is the recipe that would start the service without the model unnoticed, so add both when you update STATE on main.
- **Model list:** the list of uncommitted models in STATE §4 also leaves out Parakeet.

**What I checked**
- **Diffs:** `d824ca9..5cedfc5`, the changed older test since `23dfcd6`, the round-5 reports, the fix list, and contract 1A.2.
- **Tests:** `tests/test_deploy_units.py` and `tests/test_stt_parakeet_deploy.py` both passed, run one at a time. `git diff --check` was clean.
- **Not checked:** the full suite, mypy, ruff and the robot, including any drop-in left there from testing and whether the `journalctl` command works on it.

SIGN-OFF: APPROVED — the round-5 blockers are closed, the unit and way back are correct, and only non-blocking wording points remain.
