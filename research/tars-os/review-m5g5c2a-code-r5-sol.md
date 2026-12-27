# C2a R5 Sol

[P2] A deployment can report healthy with hearing disabled. The standard startup checklist can start `tars-audio` on a fresh or restored checkout before Parakeet is provisioned. Audio logs the model error and stays active, so the documented systemd checks can pass. Make the Parakeet checksum check a prerequisite for starting or restarting audio, and verify `STT provider ready: sherpa-parakeet` after startup. [docs/deployment.md](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/docs/deployment.md:229)

[P2] The rollback omits `daemon-reload`. Editing the installed unit and restarting as documented can leave systemd using its cached Parakeet setting. Specify editing the installed user unit, running `systemctl --user daemon-reload`, then restarting `tars-audio`. [docs/deployment.md](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c2a/docs/deployment.md:436)

Verified that the unit selects the registered Parakeet provider exactly once, all three scoped `rsync --delete` commands protect the model directory, and the older test now enforces the accepted switch. Local tests yielded 80 passed and 1 skipped.

SIGN-OFF: REJECTED — Deployment can pass its health checks with hearing disabled, and the rollback omits the systemd reload.
