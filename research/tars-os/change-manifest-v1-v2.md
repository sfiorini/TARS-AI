# v1 → v2 change manifest (review round 1 dispositions)

Purpose: the delta review verifies these fixes and MUST NOT re-review unchanged sections.
Doc: `TARS-OS/docs/plans/2026-12-13-tars-os-design.md` (now v2).

## Structural changes

| # | Change | Fixes |
|---|---|---|
| S1 | **Language: Python-only for all MVP processes.** Rust deferred behind a profiling gate (`§3.1`); D4 documented fallback satisfied by not having Rust components in MVP. `cpal` removed entirely. | H7, E1, H5 |
| S2 | **AEC has one owner (PipeWire) and a fail-closed startup assertion** (`§5.1`): resolved source must be `echo_cancel_source` or LISTENING is refused. No ALSA fallback in code. `memfd` AEC-ref removed. Config moved to `/etc/pipewire/pipewire.conf.d/` and gained `delay_agnostic` + `echo_suppression_level`. Runtime graph rate. Hardware mic gain persisted. `MCL_FUTURE` removed from ONNX-hosting processes. | H5, E2, E5 |
| S3 | **`GATING` is now a real state** with a 1200 ms deadline (`§4.2`, `§4.3`) instead of an implicit sub-protocol inside the effect executor. | E7, H3 |
| S4 | **Schema replaced with R4's tested design** (`§7.5`): no unique index on `(entity_id,predicate)`, `cardinality` field, `memory_index` + `is_active` + vec0 `doc_id` PK, delete trigger, `disambiguator`, `reminders.status`, `sync_outbox`, `clock_synced()`. Five stated invariants with tests. | H4, E9 |
| S5 | **Milestones re-cut** (`§17`): M5 Tools and M6 Display/Soak split; M1 replay reduced to reducer JSONL; S1 gains KWS/WER gates; S2 gains MODE1 reset injection; S4 measures the full model set. | H16, E1, H13, H11 |
| S6 | **Owner decision surfaced for TTS licence** (`§16.1`), default = Kitten TTS (Apache-2.0); Piper demoted to optional isolated engine. | E13, H8 |
| S7 | **Every model assigned to a process** and `intra-op = 1` (`§3.2`, `§5.3`); budget table now includes Smart Turn, CAM++, embedder, display. | H11, E10 |

## Arithmetic corrections (headline claims withdrawn)

| Claim v1 | v2 | Fixes |
|---|---|---|
| barge-in ≤100 ms to silence | **onset→silence ≤400 ms**, with a defined measurement point; ≤100 ms retained only as trigger→ring-zero | E4 |
| end-of-speech→transcript ≤550 ms | **700 ms–1 s**, with Smart Turn *trigger* 240 ms not 30–80 ms of inference | E11, E6 |
| transcript→first audio 750–1350 ms | **~1.44–1.55 s** end-of-speech→speaker | E6, R3 |
| recall <50 ms (embed 10–15 ms) | **embedder = arctic-embed-xs (15–30 ms)**, p99 ≤50 ms idle / ≤120 ms under consolidation, embedding and consolidation **off the reducer loop** | E10 |

## FSM fixes (`§4.2`)

Added: `USER_BARGE_IN` in `THINKING`; `WAKE_DETECTED` in `SPEAKING` and `FOLLOW_UP`; `ATTENDING_TIMEOUT`; `EOT_CAP_TIMEOUT` (fixes the "Um…" permanent-LISTENING deadlock); `MAX_TURN_TIMEOUT` row; `SPEAKING + TURN_FAILED`; direct `SPEAKING→IDLE` when `window == 0`; timers restarted on re-entry to LISTENING; **`event.turn_id == turn_id` guard on every timer/timeout**; `THINKING` timeout now emits `CancelLLM`+`CancelTools`+`CancelTTS` and bumps the epoch.

## Addressee gate (`§4.3`)

Face-based policy rows **deleted from MVP**; `presence` must default to UNKNOWN. Anchor captured from the **first LISTENING utterance ≥1.2 s voiced**, not the pre-roll. **Wake/tap turns bypass the gate.** **CAM++ demoted to veto** (rejects only on confident mismatch) so short follow-ups ("yes", "no") pass. Follow-up acceptance is (speaker match) OR (≥2 tokens, no other-person vocative) OR (pending-question answer within 2.5 s). Vocative rejection absolute. Honest statement that with no camera TARS cannot detect the owner turning to a friend, plus a user-controlled **conversation-lock / group-mode toggle**.

## Motion fixes (`§8`)

`MODE1` check is now **`(mode1 & 0x70) == 0x20`** (catches SLEEP) **plus exact `mode2 == 0x04`**, gate on a fresh read before every burst, with per-channel fallback and reset injection in S2. `OE`→GPIO fail-safe **removed from MVP** with the electrical reason recorded (`V_IH(min)` 3.50 V vs 3.3 V GPIO); clean stop uses `MODE1` SLEEP. INA260 cutoff gated on `battery_mode` **and** reading >1.0 V; `vcgencmd` moved off the RT loop to ~1 Hz. Torque shed order = arms first, legs last. v2 format uses **normalized `[-1,1]` travel** with `ticks_per_deg` in TOML; v1 migration requires manual clearance review. Gestures re-based on **clause onset + RMS envelope + shared sample clock**; the unbuilt "patched Piper" dependency removed from MVP; sample clock added to the IPC table.

## Protocol / security / licensing fixes

- **NDJSON** (`§9.2`): no LLM-supplied `epoch`; plain text always; metadata as a side channel; structured output only for local llama.cpp; MCP `tool_use` left native.
- **Skills sandbox** (`§10.1`): the import-allowlist-as-sandbox claim deleted; skill scripts run under the same `bwrap` confinement as MCP; dry-run is sandboxed.
- **MCP** (`§10.3`): `npx` removed (D3 — Node at runtime); `uvx` environments pre-resolved at approval; minimal mounts (`/usr`, `/lib`, `/lib64`, `/etc/ssl`) instead of `--ro-bind /`; secret broker by fd/env; per-unit `User=`; user-namespace check in `tars-doctor`.
- **Web UI** (`§11`): session-token auth, strict Origin/CSRF, default bind `127.0.0.1`, rate limiting.
- **Display** (`§12`): `module_ui_*` reuse removed (D2/CC-BY-NC violation); procedural Three.js twin instead of converted NC STLs; headless DRM gate.
- **Licensing** (`§16`): Piper corrected to GPL-3.0; sherpa KWS weights flagged as no-explicit-grant; fork's character card excluded (author our own).
- **Deployment** (`§14`): per-unit `User=`, PipeWire user session / `XDG_RUNTIME_DIR` explicit, `PRAGMA user_version` migrations, functionally-defined health check, TOML-vs-SQLite precedence rule.
- **Testability** (`§15`): executor/integration layer added; persisted boot epoch + monotonic turn counter; replay guarantee restated as event-order not timing; capture retention specified.

## Deliberately NOT changed (do not re-raise)

- The overall System-1/System-2 process split (both reviewers accepted process isolation as the fix).
- The reducer-as-sole-writer design.
- PipeWire as the AEC owner (an owner decision, D-level).
- Adopting `agentskills.io` `SKILL.md` and MCP `2026-07-28`.
- The 200 ms barge-in sustain threshold (both reviews defended it).
- Hardware freeze (D1) and the MVP feature set (D6).
