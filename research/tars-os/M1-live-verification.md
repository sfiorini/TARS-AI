# M1 — live verification on the robot (2026-12-14)

Ran the merged code as a **deployed system** on the Pi 5, not just as a test suite.

## Deployed
- repo at `~/TARS-OS`, venv installed editable (`pip install -e ".[dev]"`).
- `/etc/tars/secrets.toml` created 0600 owned by `stefano` (the core refuses to start without it, §10.3).
- `tars-core.service` and `tars-doctor.service` installed into `~/.config/systemd/user/`,
  `tars-core` enabled and started.
- `/etc/systemd/system/user@.service.d/99-tars-rt.conf` (installed earlier) now effective after reboot.

## Observed

| check | result |
|---|---|
| `tars-core.service` active, `NRestarts=0` after 22 s | **PASS** (previously killed at 10.101 s by the watchdog) |
| bus socket | `srw-------` (0600) |
| transport | `ss -xl` → **`u_seq LISTEN`** (SEQPACKET) |
| state file | `{"state":"IDLE","mode":"normal","turn_id":0,"epoch":0,"boot_generation":"1-4856381c…"}` |
| restart → boot generation | `1-4856381c…` → `2-d860b4e9…` (changed) |
| live bus drive | `Tap` → `ATTENDING`; `AudioReady(turn, ack=1, boot)` → **`LISTENING`, turn 1** |
| wrong identity | `AudioReady` with empty `boot_generation` **dropped** (fail-closed) |
| ATTENDING timeout | observed abort back to `IDLE`, turn incremented |
| web shell (standalone) | GET 200 · POST no token 401 · wrong token 401 · no Origin 403 · valid+Origin 200 |
| `tars-doctor` in **service context** | **8/8 PASS** — bus seqpacket, pipewire echo-cancel + links, rt_priority, memlock+mlockall, secrets 0600, PCA9685 MODE1/MODE2, thermal 63.1 °C, bus socket 0600 |
| suite on the Pi | **519 passed** |

## Open M1 gaps found by this run (none is an M2 feature)

1. **The web shell is unwired.** `python -m tarsos.web` constructs its own `app.state`; a mode change
   updates that copy and reports `locked`, while the core stays `normal`. Known P2 from the review; it needs
   `create_app(core=…)` (or serving from the core) so the UI is a view of the authoritative world.
2. **No startup logging.** `journalctl --user -u tars-core` shows **no entries** — nothing logs at startup,
   so a silent failure leaves no trace. Design §14 says logging is first-class (JSONL + session/turn ids).
3. **`ack_id` is not observable to bus clients.** M1 does not forward effects over the bus, so a driver
   must assume `ack_id=1` after the first `Tap`. M2's audio process needs `PlayAck` to learn it.
4. **`tars-doctor.service` is installed but not scheduled; the web shell has no unit.**
5. **Reboot persistence not yet exercised.** `tars-core` is enabled (symlink present) but the robot has not
   been rebooted since deployment.

---

## Closure pass — approved by both reviewers, redeployed 2026-12-14

Review: R1 split (Hydrogen REJECTED with 3 verified P1s in `broadcast`; deepseek APPROVED with 7 P3);
fix round; R2 delta **APPROVED 2/2** (F1–F6 all FIXED, no new defects). Ledger:
`review-m1-closure-r1-*.md`, `review-m1-closure-r2-*.md`. Pushed `main` @ `0305e82`.

### Re-verified live on the Pi after redeploy (546 tests pass there, 544/2 skipped laptop)
| check | result |
|---|---|
| `tars-core.service` JSONL startup record | `boot_generation`, `transport=seqpacket`, `bus_socket`, `pid` |
| journald | `journalctl _UID=1000` shows the record; **`--user` shows nothing because the image sets `Storage=volatile`** (SD-card wear). Not a code fault; documented decision pending |
| core-served web | GET 200 · POST no token 401 · token-only 403 · token+Origin 200 → state file `"mode":"locked"`, GET agrees |
| effect broadcast | `Tap` → 11 effects in reducer order (7×`CancelTimer`, `PlayAck`, 2×`ArmTimer`, `PublishState`); `ack_id` learned from `PlayAck`, no assumption; `AudioReady` → `LISTENING` |
| `tars-doctor.timer` | enabled, hourly + `Persistent=true`; ran `success` at boot, returns to `inactive` (no RemainAfterExit) |
| **reboot** | `tars-core` enabled & active, `NRestarts=0`, fresh `boot_generation` `16-…`, state IDLE/normal, timer enabled and fired after boot |

### Operator items still open (configuration, not code)
- The unit does not set `TARS_SESSION_TOKEN`/`TARS_ALLOWED_ORIGIN`, so the deployed service is
  headless until those are provided (a drop-in). A web-config typo is fatal to the core by design.
- Journald is volatile; `tars-core.jsonl` is the durable log.
