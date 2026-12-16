# M5 — Accepted-limitations record & guards: evidence

**Status: IMPLEMENTED, AWAITING REVIEW** (implementer Ember, 2026-12-16).
Docs + tests only; no product behaviour changes; **not deployed** to
`~/TARS-OS` (Pi runs used `~/tars-os-test` scratch, three model dirs
excluded). Commits (TARS-OS `main`): P1 `c2858e2`, P2 `ff07367`.

## P1 — limitations register (`docs/limitations.md`, commit `c2858e2`)

Register rows L1–L13, each with statement, evidence, owner-decision
reference, impact, revisit trigger and status. Cross-linked from
`docs/STATE.md` §7 and design §18 (risk row 11).

Row ↔ evidence mapping (every number verified against the cited
file/code, none from memory):

| Row | Claim verified against |
|---|---|
| L1 barge-in OFF / ≤400 ms NOT MET | `S1b-onset-evidence.md` (5/30 clips ≥200 ms, longest 448 ms; raw −20.1 LUFS); `S1b2-level-evidence.md` (−12 dB passes at −31.95 LUFS, unshippable); producers construct no `UserBargeIn` (AST guard, P2) |
| L2 reminder at-most-once | `M3-evidence.md`; `core.py` claim-then-speak + rollback; `test_memory_core.py::test_rejected_reminder_speech_rolls_back_to_pending` |
| L3 D18 bystander risk | `S1-evidence.md` §S5 (48/720 false accepts, 60.7 % 95 % LB); `D18-evidence.md`; `M5-P2-evidence.md`. Gates ≥100/condition, 100–200 confusers, ≈30 h negatives marked **pending Owner Training (M11)**, not met |
| L4 freed-rowid aliasing | `M4-evidence.md` P2c + `DECISIONS.md` M4 P2 record + STATE §7. Stale M3 future-tense (“P2 recall must over-fetch”) rewritten: over-fetch is implemented; only the vec-less max-rowid path stays deferred; trigger = concrete wrong hit |
| L5 node-skip on Pi | `M3-evidence.md` P4 residual; `test_memory_api.py::_run_page_helpers` (explicit skip reason) |
| L6 MemoryMax headroom | `M4-evidence.md` P2: VmHWM 246,304 kB probe / 242,752 kB post-reboot vs 1,048,576 KiB → 783.5 / 786.9 MiB headroom; point-in-time scope stated; sustained ceiling pending **M9** soak (renumbered from M4-era M6/M10 text) |
| L7 speaker 0.30/0.10 provisional | `speaker.py` thresholds + calibration comment; `M2-P45-evidence.md` (“rule (a) is not yet an anti-bystander control”). Marked **pending Owner Training (M11)**; no validation claim |
| L8 rule-based consolidation | Design §7.3 M3 clarification; `M3-evidence.md` |
| L9 TTS pacing soak residual | `M2-P6-evidence.md`; STATE §7. Re-run pending **M9** 24 h soak |
| L10 real-pipe >10 s embed risk | `M2-P45-evidence.md`: 819.8 ms median vs ~341 ms budget, computed on injected audio. Marked **pending Owner Training (M11)**; harness shipped (`M5-P2-evidence.md`) |
| L11 classic `gain -n -3` ceiling match | `models/tars_dsp_classic.toml` header (empirical corpus match; quiet clauses <0.708 not boosted; waveform r≈0.18 vs SoX oracle, spectral r=1.0); STATE §7. Tuning by ear pending M11 |
| L12 natural per-clip spread | STATE §7 natural measurements (median/TP gate only, no compression; out-of-band clips all short). Tuning by ear pending M11 |
| L13 consolidation snapshot window (added) | `M4-evidence.md` P1 deferred residual; STATE §7. Material residual from M4 not in the plan's L1–L10 list |

## P2 — guard tests (commit `ff07367`)

New guards in `tests/test_m5_limitations_guards.py` (+1 in
`test_memory_api.py`). Each was **mutation-checked**: temporarily
mutated the pinned boundary, confirmed the guard fails, reverted
(git checkout; node-reason mutation restored by reverse edit).

| Guard | Pins | Mutation → red |
|---|---|---|
| `test_barge_in_never_constructed_by_shipped_producers` | AST: `audio.py`/`tts.py` construct no `UserBargeIn`. Honest note: **no barge-in enable flag exists to pin** — the shipped structure is fail-closed by absence; the reducer handler remains but is unreachable from producers. Behavioural capture-path coverage pre-exists (`test_audio_controller.py` asserts no `UserBargeIn` emitted) | appended a `UserBargeIn(...)` constructor to `audio.py` → FAILED |
| `test_memory_max_is_exactly_1g[tars-core\|tars-audio\|tars-tts]` | Exactly one `MemoryMax=1G` per unit (strengthens pre-existing presence-only assert in `test_deploy_units.py`) | `1G→2G` in tars-core unit → FAILED |
| `test_page_helpers_skip_reason_names_node_absent` (in `test_memory_api.py`) | Behavioural: with `shutil.which` patched away, `_run_page_helpers` raises Skipped matching “node not available” on any host | skip reason edited → FAILED |
| `test_reminder_claim_rollback_fired_once_sequence` | Store sequence the poller depends on: due → claim (fired, leaves due set, second claim `None`) → rollback to pending (`fired_at` cleared, due again) → pending-rollback no-op → re-claim once. Poller-loop behaviour pre-covered (`test_memory_core.py`) | rollback UPDATE status `'fired'→'cancelled'` → FAILED |
| `test_v5_dsp_file_byte_identical` | sha256 of `models/tars_dsp.toml` bytes (`515813bf…5498` @ `6261da8`); any edit incl. comments must update the hash deliberately | appended a comment line → FAILED |

**Already covered — cited, not duplicated:** `reminders_truncated`
exact-boundary semantics (`test_memory_api.py`: limit==hits ⇒ False,
+1 hit ⇒ True, 500/501-row pair, later-class cases); v5 *graph*
byte-identical rendering + profile set `{tars,natural,classic}` +
legacy un-hashed ack never accepted (`test_tts.py`); reminder
poller rollback/tap-race (`test_memory_core.py`); single-claim
atomics (`test_memory.py`). No tautologies added: every new guard
failed under its mutation above.

No guard uncovered a product defect (all boundaries held as
documented; mutations were reverted, tree clean of them).

## Suites

Baseline @ `6261da8`: laptop 1725 passed / 5 skipped, Pi 1728 / 2.

- **Laptop:** **1732 passed, 5 skipped** (+7 new guards), mypy strict
  clean (27 files), ruff clean.
- **Pi scratch** (`~/tars-os-test`, rsync excluding `.venv`,
  `__pycache__`, `.git`, `.*cache`, and the three model dirs;
  `~/TARS-OS` deployed tree untouched — model dirs verified still
  present after): **1735 passed, 2 skipped**, mypy strict clean
  (27 files), ruff clean. Node absent on the Pi (expected): the two
  page-helper tests skip with the named reason
  (`SKIPPED [2] tests/test_memory_api.py:902: node not available: …`);
  the new node-skip guard passes there because it patches
  `which()` away itself.

## Residuals / honest notes

- P1–P3 are **implemented, awaiting review**; STATE §2/§6 say so.
  Closure (M5 CLOSED) is the orchestrator's call after 2/2.
- L3/L7/L10 (+ L11/L12 by-ear tuning) remain **pending Owner
  Training (M11, D22)** — harnesses shipped, session waits for the
  owner's explicit “go”. Nothing in the register claims them
  validated.
- The v5 byte-hash guard is deliberately strict (comment-only edits
  fail it); that is the task's “byte-identical” requirement, stated
  in the test.
- Docs cross-link *resolution* (link targets exist) is M10's docs
  audit per plan; not claimed here.
