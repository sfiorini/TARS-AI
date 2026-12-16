# M5 — Accepted-limitations record & guards: evidence

**Status: ROUND-1 FIXES COMPLETE, AWAITING ROUND-2 REVIEW** (original P1–P3
by Ember; R1 fixes by Hydrogen, 2026-12-16). Docs + tests only; no
product behaviour changes; **not deployed** to `~/TARS-OS` (Pi runs used
`~/tars-os-test` scratch, three model dirs excluded).
Commits (TARS-OS `main`):
- Initial package: P1 `c2858e2`, P2 `ff07367`, P3 `16b4b82` (plus orchestrator model-deprecation note `e1a5fa0`).
- Round-1 fixes: Fix 3 `fd7cba8`, Fix 5 `9d6e7b8`, Fix 1 `81c1639`, Fix 2 `aa29254`, Fix 4 `c14ea5f`, STATE suite update `66aede3`.

## P1 + R1 — limitations register (`docs/limitations.md`)

Register rows L1–L22, each with statement, evidence, owner or milestone
record reference, impact, revisit trigger and status. Cross-linked from
`docs/STATE.md` §7 and design §18 (risk row 11), listing all three guard
test files (`tests/test_m5_limitations_guards.py`,
`tests/test_memory_api.py`, `tests/test_memory_core.py`).

Row ↔ evidence mapping (every number verified against the cited
file/code, none from memory):

| Row | Claim verified against |
|---|---|
| L1 barge-in OFF / ≤400 ms NOT MET | `S1b-onset-evidence.md` (5/30 clips ≥200 ms, longest 448 ms; raw −20.1 LUFS); `S1b2-level-evidence.md` (−12 dB passes at −31.95 LUFS, unshippable); package-wide AST guard (`tests/test_m5_limitations_guards.py::test_barge_in_never_constructed_by_shipped_producers`) + capture behavioural check (`tests/test_audio_controller.py::test_speech_then_600ms_silence_emits_events`) |
| L2 reminder at-most-once | `M3-evidence.md`; `core.py` claim-then-speak + rollback; `tests/test_memory_core.py::test_core_reminder_claim_before_synthesize_and_pre_frame_rollback` (CoreLoop guard), `test_rejected_reminder_speech_rolls_back_to_pending`, `tests/test_m5_limitations_guards.py::test_reminder_claim_rollback_fired_once_sequence` (store guard), `tests/test_memory.py::test_claim_reminder_*` |
| L3 D18 bystander risk | `S1-evidence.md` §S5 (48/720 false accepts, 60.7 % 95 % LB; confusers 0/39·0/30) and **Retraction 2** (the “Piper 0/100” figure is retracted as a harness artefact; corrected pilot replay 100/100 exact phrase, 37/39 confusers at threshold 0.5 — pilot model, not shipped spotter); `M2-P4-evidence.md` §3 (robot speaker playback 0/2); `D18-evidence.md`; `M5-P2-evidence.md`; `src/tarsos/domain.py` (`Source.gate_bypassing()`, defined) + `src/tarsos/reducer.py` (caller; bypasses entire gate). Gates ≥100/condition, 100–200 confusers, ≈30 h negatives **pending Owner Training (M11)** |
| L4 freed-rowid aliasing | `M4-evidence.md` P2c + `DECISIONS.md` M4 P2 record + STATE §7. Over-fetch (`over_fetch=3`) implemented; only vec-less max-rowid delete+reuse path stays deferred; trigger = concrete wrong hit |
| L5 node-skip on Pi | `M3-evidence.md` P4 residual; `tests/test_memory_api.py::_run_page_helpers` — skip pinned by `tests/test_memory_api.py::test_page_helpers_skip_reason_names_node_absent`, node-present execution pinned by `tests/test_memory_api.py::test_page_helpers_execute_when_node_present` |
| L6 MemoryMax headroom (`tars-core` + `tars-audio`) | `M4-evidence.md` P2 (`tars-core` VmHWM 246,304 kB probe / 242,752 kB post-reboot vs 1,048,576 KiB → 783.5 / 786.9 MiB headroom, point-in-time scope, sustained ceiling pending **M9** soak); `M2-P45-evidence.md` Fix 6 (`tars-audio` 11-turn plateau 735.7 MiB VmHWM vs 1,024 MiB → ≈288 MiB / ~28 % headroom on the MiB basis; M2-P45's "264 MB / 26 %" used 1G=1000 MB — corrected; still "thin for additions"). Guards: `tests/test_m5_limitations_guards.py::test_memory_max_is_exactly_1g` & `test_no_systemd_dropin_overrides_memory_max` (presence check in `tests/test_deploy_units.py::test_unit_restarts_on_failure_with_notify_watchdog`) |
| L7 speaker 0.30/0.10 provisional | `speaker.py` thresholds; `gate.py` (`ever_enrolled` rule-(b) vs rule-(c)); `M2-P45-evidence.md` (“rule (a) is not yet an anti-bystander control”); per-run live sims: `M2-P5b-live-verification.md` (0.72/0.40 vs 0.79 clean), `M2-closure.md` (0.40–0.72 vs 0.79), `M2-P6-evidence.md` §11 (24× MATCH min 0.406 / median 0.762 / max 0.908; 24 rule-(b) admissions for `<1.2 s` before enrolment). Marked **pending Owner Training (M11)** |
| L8 rule-based consolidation | Design §7.3 M3 clarification; `M3-evidence.md` |
| L9 TTS pacing soak residual | `M2-P6-evidence.md`; STATE §7. Re-run pending **M9** 24 h soak |
| L10 real-pipe >10 s embed risk | `M2-P45-evidence.md`: 819.8 ms median vs ~341 ms budget, computed on injected audio. Marked **pending Owner Training (M11)**; harness shipped (`M5-P2-evidence.md`) |
| L11 classic `gain -n -3` ceiling match | `models/tars_dsp_classic.toml` header (empirical corpus match; quiet clauses <0.708 not boosted; waveform r≈0.18 vs SoX oracle, spectral r=1.0; paired with `TARS_TTS_SPEAKER=0`, D16 default `neutral`/5 otherwise); `src/tarsos/tts.py`; STATE §7. Tuning by ear pending M11 |
| L12 natural per-clip spread | STATE §7 natural measurements (median/TP gate only, no compression; out-of-band clips all short). Tuning by ear pending M11 |
| L13 consolidation snapshot window | `M4-evidence.md` P1 deferred residual; STATE §7 |
| L14 no camera/vision (`presence=UNKNOWN`) | Design §4.3 (lines 236, 249), §13, §17; `src/tarsos/domain.py` (`World.presence`); `DECISIONS.md` D6. Phase 2 |
| L15 English-only MVP (`languages={'en'}`) | `src/tarsos/stt.py`, `tts.py`, `llm.py` registries; `S1-evidence.md` (owner Italian speaker, 4 % vs 27 % WER); `DECISIONS.md` D8 (Italian Parakeet Phase 2, 1.5–2.0 GB RAM trade) |
| L16 no local LLM / remote OmniRoute dependency | `src/tarsos/llm.py` (`stub`/`openai-compatible`/`anthropic` only); design §9.4 (`Qwen3-0.6B` unimplemented); `DECISIONS.md` D17 |
| L17 ≈3.0 s median turn latency & batch-only STT | `M2-P6-evidence.md` §5 (≈3.0 s follow-up median: 600 ms + 1416 ms + 1006 ms); `M2-P5b-live-verification.md` (~3.1 s); design §5.5 (≈2.0–2.2 s budget, ~0.8–1.0 s over) & §6.1; `S1-evidence.md`; `src/tarsos/stt.py` |
| L18 Smart Turn reserved/startup-refused | `M2-P4-evidence.md` §7 (`PauseRuleEndpointProvider` 600 ms; `smart-turn` startup-refused exit 2); `S3-evidence.md` (146 ms/+69 MB/6/30 false-holds); `src/tarsos/audio.py` (`EndpointProvider` must widen to `is_complete(pcm, voiced_ms)`) |
| L19 S4 continuous-synthesis thermal rerun owed | `S4-evidence.md` (77.4 °C FAIL; M2 P6 addendum 70.3 °C clip-paced); `M2-P6-evidence.md` §4/§6/§11 (67.0 °C re-run, hot-room caveat); `M2-closure.md`; `M5-P2-evidence.md`. Rerun pending M9 soak / M11 |
| L20 `PRAGMA synchronous=NORMAL` trade-off | `src/tarsos/memory.py` module docstring & `__init__`; `M3-P1-evidence.md` R1 fixes |
| L21 GPL-3.0 TTS isolated in `tars-tts` | `THIRD-PARTY.md`; `src/tarsos/tts.py`; `deploy/systemd/tars-tts.service`; `pyproject.toml`; `DECISIONS.md` D7; design §16.1 |
| L22 no hardware servo kill path under D1 | Design §8.7.6, §14.3 (`OE`→3.3 V out-of-spec vs 5 V `V_IH(min)=3.50 V`), §18 risk 9; `DECISIONS.md` D1 (M6 servo scope) |

## P2 + R1 — guard tests (`ff07367`, `fd7cba8`, `9d6e7b8`)

Guards live in `tests/test_m5_limitations_guards.py`,
`tests/test_memory_api.py`, and `tests/test_memory_core.py`. Each new or
hardened guard was **mutation-checked** red before revert:

| Guard | Pins | Mutation → red |
|---|---|---|
| `test_barge_in_never_constructed_by_shipped_producers` (`tests/test_m5_limitations_guards.py`) | AST scan across all `src/tarsos/*.py`: `UserBargeIn` defined only in `domain.py` (no calls), referenced only in `reducer.py` (no aliasing/construction), and never imported/aliased/referenced/constructed by any other module. Behavioural capture-path check pre-exists (`test_audio_controller.py::test_speech_then_600ms_silence_emits_events`) | (1) `from tarsos.domain import UserBargeIn as B` in `audio.py` → FAILED; (2) `import tarsos.domain as _d; _d.UserBargeIn(turn_id=1)` in `core.py` → FAILED; (3) `from tarsos.domain import UserBargeIn as _B; _B(turn_id=1)` in `reducer.py` → FAILED |
| `test_memory_max_is_exactly_1g[tars-core\|tars-audio\|tars-tts]` + `test_no_systemd_dropin_overrides_memory_max` (`tests/test_m5_limitations_guards.py`) | Regex `^\s*MemoryMax\s*=\s*(.*?)\s*$` across unit files AND `deploy/systemd/*.service.d/*.conf` drop-ins: every effective value is `1G` and no drop-in overrides `MemoryMax` (strengthens presence-only check in `tests/test_deploy_units.py`) | (1) `1G→2G` in `tars-core.service` → FAILED; (2) temporary `deploy/systemd/tars-core.service.d/99-mem-override.conf` with `MemoryMax = 2G` → FAILED on both tests |
| `test_page_helpers_skip_reason_names_node_absent` + `test_page_helpers_execute_when_node_present` (`tests/test_memory_api.py`) | Behavioural L5 pair: with `shutil.which` patched to `None`, `_run_page_helpers` raises `Skipped` matching `"node not available"`; with `shutil.which` stubbed to `/fake/bin/node` and `subprocess.run` stubbed to rc=0, `_run_page_helpers` executes rather than skips | Skip reason edited → FAILED (`test_page_helpers_skip_reason_names_node_absent`) |
| `test_core_reminder_claim_before_synthesize_and_pre_frame_rollback` (`tests/test_memory_core.py`) + `test_reminder_claim_rollback_fired_once_sequence` (`tests/test_m5_limitations_guards.py`) | L2 CoreLoop + store guards: at `synthesize_reminder` entry (before any frame plays) `store.get_reminder(rid).status == "fired"`, `due_reminders() == []`, `claim_reminder(rid) is None`, second `_poll_reminders_once() is False`; pre-first-frame send failure and pre-first-frame `Tap()` cancel each roll back to `"pending"`; post-turn recovery fires once. Store guard pins `due → claim → rollback → due → re-claim` primitives | (1) CoreLoop mutated to speak-then-mark (`reminder = due[0]` before dispatch) → FAILED at `assert status == "fired"` (`'pending' == 'fired'`); (2) rollback UPDATE `'fired'→'cancelled'` → FAILED |
| `test_v5_dsp_file_byte_identical` (`tests/test_m5_limitations_guards.py`) | sha256 of `models/tars_dsp.toml` bytes (`515813bf…5498` @ `6261da8`; aligned to Notes v5 parity, not L11 classic); any edit incl. comments must update the hash deliberately | Appended a comment line → FAILED |

**Already covered — cited, not duplicated:** `reminders_truncated`
exact-boundary semantics (`test_memory_api.py`: limit==hits ⇒ False,
+1 hit ⇒ True, 500/501-row pair, later-class cases); v5 *graph*
byte-identical rendering + profile set `{tars,natural,classic}` +
legacy un-hashed ack never accepted (`test_tts.py`); reminder
poller tap/reschedule races (`test_memory_core.py`, `test_memory_api.py`);
single-claim atomics (`test_memory.py`).

No guard uncovered a product defect (all mutations were reverted; tree
clean of them).

## Suites

Baseline @ `6261da8`: laptop 1725 passed / 5 skipped, Pi 1728 / 2.
R1 baseline @ `16b4b82`: laptop 1732 passed / 5 skipped, Pi 1735 / 2.

Post-R1-fixes final tree @ `66aede3`:

- **Laptop:** **1735 passed, 5 skipped** (98.52 s), mypy strict
  clean (`Success: no issues found in 27 source files`), ruff clean
  (`All checks passed!`).
- **Pi scratch** (`~/tars-os-test`, rsync excluding `.venv`,
  `__pycache__`, `.git`, `.*cache`, and the three model dirs;
  `~/TARS-OS` deployed tree untouched — all three model dirs verified
  intact after): **1738 passed, 2 skipped** (113.22 s), mypy strict
  clean (`Success: no issues found in 27 source files`), ruff clean
  (`All checks passed!`). Node absent on the Pi (expected): the two
  page-helper tests skip with the named reason; both `test_page_helpers_*`
  behavioural guards pass on both hosts.

## Residuals / honest notes

- R1 fixes complete (`fd7cba8..66aede3`), awaiting round-2 delta review
  (these fixes only). Closure (M5 CLOSED) is the orchestrator's call
  after 2/2; not deployed.
- L3/L7/L10 (+ L11/L12 by-ear tuning; L19 continuous-synthesis thermal
  rerun tracked in M9 soak / M11) remain **pending Owner Training
  (M11, D22)** — L3/L7/L10 harnesses shipped (`scripts/m5_*.py`),
  session waits for the owner's explicit “go”. Nothing in the register
  claims them validated.
- The v5 byte-hash guard is deliberately strict (comment-only edits
  fail it); that is the task's “byte-identical” requirement, stated
  in the test.
- Docs cross-link *resolution* (link targets exist) is M10's docs
  audit per plan; not claimed here.
