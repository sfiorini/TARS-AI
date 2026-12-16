# M2 — Conversation: CLOSED (2026-12-15), one operator check outstanding (reboot persistence)

Packages P1–P6 + P4.5 + P5a/P5b all reviewed under the two-reviewer protocol (Hydrogen +
subq-savant; deepseek/hy4-flash stalled and were replaced). Final code: TARS-OS `main` @ `232fb6e`.
Suites: laptop 1100 passed / 3 skipped · Pi 1103 passed (py3.13); mypy strict 19 files; ruff clean.

## Live on the robot
- `tars-core` (llm provider openai-compatible → OmniRoute https://omniroute.fiorinis.com/v1,
  model auto-fast-free, key in /etc/tars/secrets.toml), `tars-audio` (STT sherpa base.en, wake
  spotter, CAM++ speaker embedder dim=512, VAD/endpoint, sample clock), `tars-tts` (Piper voice=tars
  speaker=5, DSP chain v5, cached ack) — all `Type=notify`, `WatchdogSec=10`, enabled, active,
  NRestarts=0. `tars-doctor` **9/9 PASS** in service context (incl. `systemd_units` active+enabled).
- Real-brain live run: Tap → question → OmniRoute reply in TARS voice → FOLLOW_UP → follow-up
  accepted via rule (a) MATCH (sim 0.399) → second reply. Soak re-run: 32 turns, 24× MATCH
  (sim 0.406–0.908), 24× unknown(anchor=False) rule (b), peak 67.0 °C, units stable 480 s.
- M2 exit criteria: 10-turn conversation with one wake word — **met** (soak: tap + follow-ups, FSM
  always returns IDLE); conversation lock — met (Mode.locked → SPEAKING→IDLE direct); pre-roll
  seeded A/B — met; cached ack ≤80 ms (process-side) — met; GATING protocol — met; separate
  processes — met. **Barge-in ≤400 ms — NOT MET** (0b gates failed; barge-in ships off, stated).
- Live wake word: demonstrated once live (WakeDetected accepted at 2.39 s after tap; live recording
  scored 2.176) — level-sensitive (normal voice hits, clipped/loud misses).

## Open items (recorded, not blocking M2)
1. ~~Reboot persistence~~ — **VERIFIED 2026-12-15** (after reboot: tars-core/audio/tts active Type=notify
   WatchdogUSec=10s NRestarts=0 enabled; timer enabled+active; state IDLE, boot_generation 29-…;
   logs llm provider openai-compatible + STT/wake/embedder/tts ready; doctor 9/9 PASS incl.
   systemd_units). **Legacy TARS-AI autostart disabled**: system unit undervoltage-watchdog.service
   stopped+disabled; ~/.config/autostart/tars-ai.desktop moved to ~/.config/tars-autostart-disabled/
   (renaming to .disabled was not enough — the xdg generator still picked it up) + daemon-reload.
2. Threshold 0.30 provisional (single owner, no second human in room measured); live similarity
   lower than clean clips (0.40–0.72 vs 0.79).
3. P6 round-3 P3s fixed by the orchestrator post-approval in `232fb6e` (writer-exception cleanup,
   fail-closed playback_error, wake-source wait, match-only sim stats) — tests green both platforms.
4. Continuous-synthesis thermal load (original S4 FAIL 77.4 °C) not re-run; M2 load measured
   70.3 °C (clip-paced).
