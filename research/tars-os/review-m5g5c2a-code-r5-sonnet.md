# C2a R5 Sonnet

I've finished checking the diff, the deploy documents and the two test files, and here is the result.

**Findings**

**[P2] The way back to whisper does not work as written.** See `deploy/systemd/tars-audio.service:64-65` and `docs/deployment.md:435-438`.
- **Case:** units are copied into `~/.config/systemd/user/` (`docs/deployment.md:217`, and the `cp` step in `docs/STATE.md` §5). The owner wants whisper back and follows "set sherpa-onnx here / in that unit and restart tars-audio".
- **Wrong result:** editing the repo file `deploy/systemd/tars-audio.service`, which the doc names, and restarting changes nothing on the running service. Editing the installed copy and restarting without `daemon-reload` keeps the old loaded environment. In both cases Parakeet keeps running.
- **Fix:** say to set the line in `~/.config/systemd/user/tars-audio.service`, then run `systemctl --user daemon-reload && systemctl --user restart tars-audio`. Add that the next unit copy from the repo puts Parakeet back unless the repo line is changed too. Use the same wording in both places.

**[P3] The documented deploy recipe can start the service without the model and not flag it.**
- `docs/STATE.md:410-421` copies the units and restarts without checking the model.
- `doctor.py` has no speech-to-text check, so a missing model shows only as an error in the `tars-audio` log.
- The requirement is stated in `docs/deployment.md`, so this does not block.
- **Fix:** run `sha256sum -c ../parakeet-tdt-0.6b-v3.sha256` in the model directory before the restart in that recipe.
- `docs/STATE.md:391` also leaves Parakeet out of its list of models that are not committed.

**[P3] One sentence is now misleading.** `docs/deployment.md`, in the Memory paragraph, says "the cap rises before the switch so the switch needs no unit change". The switch was itself a unit change. Suggested wording: "the cap was raised before the switch".

**What I checked**
- **Unit:** it sets `TARS_STT_PROVIDER=sherpa-parakeet` once, the registry knows the name, and the code default is still `sherpa-onnx`.
- **Model removal:** the `--delete` rsync commands in `docs/deployment.md`, `AGENTS.md` and `docs/STATE.md` all exclude the Parakeet directory, so the documented deploy does not remove the model. The new test does not cover `docs/STATE.md`.
- **Changed older test:** it now requires the exact single line, which is stricter than a presence check and hides nothing.
- **Tests:** `tests/test_deploy_units.py` had 33 passed and `tests/test_stt_parakeet_deploy.py` had 7 passed.
- **Not checked:** the robot, including what is installed there or whether a test drop-in override is still present. I did not run the full suite, mypy or ruff.

SIGN-OFF: REJECTED — the documented way back to whisper (edit the unit and restart) leaves Parakeet running because the installed copy and `daemon-reload` are missing.
