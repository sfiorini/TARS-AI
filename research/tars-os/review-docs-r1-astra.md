# M6 P8 closure docs — review R1, gpt-6.3-astra (medium): REJECTED

Scope: `git diff f75beea..241df8b` in `/Users/stefano/Projects/TARS-OS` (docs-only: `AGENTS.md`,
`README.md`, `docs/STATE.md`, `docs/deployment.md`, `docs/limitations.md`, P1/P2/P4 plan records).
Full/cold documentation-accuracy review against code and the archive.

## Findings
- **[P1] Maintenance gate misdescribed.** The socket row implied `TARS_SERVO_MAINTENANCE` enables the
  control socket, and the env row implied disabling maintenance disables motion. In fact the socket
  always runs; `status`, `abort` and the `voice_play`/`voice_accept`/`voice_start`/`voice_release`
  handshake bypass the gate, and `status` additionally skips session/boot/request-id/nonce checks.
  Evidence: `servo_main.py`, `maintenance_owner.py` (gate placed after `status`/`abort`/`voice_*`),
  `maintenance_control.py`.
- **[P1] Calibration activation implied a running owner.** `activate`/`rollback` take
  `ServoOwnershipLock`, so the owner must be **stopped**; the instruction sent the operator into a
  state where activation refuses (and contradicted the P3 section's own statement).
  Evidence: `motion_cli.py` calibrate branch, `calibration_store.activate/rollback`.
- **[P1] Voice grammar understated the trigger surface.** Bare movement IDs and display names
  dispatch even with an empty registry (canonical + space-normalized forms); the docs listed only
  aliases/triggers and generated `do/play/...` forms, materially understating L44's risk.
  Evidence: `movement_store._generated_phrases`, `match_voice_command`, tests.
- **[P1] Resume/status text contradicted completed P8 work.** `STATE` §2 said "P6 closure awaits P8
  decisions/planning" and "six open owner decisions … no P8 product code"; remaining-plan item 8
  claimed M6 P1–P5 "CLOSED and deployed"; item 9 still called M7 "planned"; `AGENTS.md` said "6 open
  owner decisions; no product changes yet"; `README.md` said motion awaited "owner decisions and a
  tuning/sequence-authoring tool". A resuming agent could restart finished planning/implementation.
- **[P2] Pre-acceptance cancellation promised a spoken refusal.** A tap/wake cancels the pending
  request and tears the turn down silently (regression asserts empty TTS); only owner refusal/expiry
  on a still-current turn speaks.
- **[P2] Example workflow omitted explicit approval.** The flow went `qualify` → `test --go` with no
  `approve`, which fails; no approval invocation appeared anywhere in the guide.
