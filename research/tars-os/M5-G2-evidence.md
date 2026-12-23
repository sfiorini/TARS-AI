# M5-G2 evidence: emotion parts and safe expressive sequences

**CLOSED 2026-12-22, approved 2/2 at `48286f0`, merged to TARS-OS `main` as `cf19c8d`.** Simulation only. Not deployed, not wired into conversation (G3), no hardware used.

## What it contains
- `emotion.py`: hidden tone tag filter, instruction, reminder, word rules, selection (amendments A6, A7). The A5 embedding classifier failed its stop rule and was removed.
- Eight `talk_*` sequences in three safe families, one validator, speed caps, paired heights, prefix recovery, approval rules.
- Capped arms: INA260 sample age is checked on every tick, before each burst, and in the driver right before the transport write.

## Verification at `48286f0` (merge tree identical)
- Laptop 4,397 passed, 0 failed. Pi scratch copy 4,392 passed, 0 failed. mypy, ruff, diff check clean. Pi services 0 restarts, `tars-servo` inactive.
- Orchestrator's own checks: arm grammar against a separate regular-expression version, 3,050,042 mutated sequences, 1,511,807 of 9 or more moves, 0 mismatches (`1ab80c0`);
  240 real-loop runs with irregular write latency, 0 violations (`1ab80c0`); tag filter against a separate version, 1,311,869 random inputs and chunkings, 0 mismatches (`03a274d`; the filter grammar did not change after that).
- Reviewers' probes: 8.6 million arm sequences (Sonnet, R4); 1,500 capped runs with slow or failing reads, no burst on a sample older than 200 ms (Sonnet, R6).

## Reviews
| Round | Commit | Sonnet | Sol |
|---|---|---|---|
| R1, R2, R3 (motion) | `54e5acc`, `85454d3`, `ac419e0` | rejected | rejected |
| R4 (motion fixes, emotion cold) | `d43f48e` | approved | rejected |
| R5 | `9d50fb5` | approved | rejected |
| R6 | `48286f0` | approved | approved |

One finding not adopted: a cancellation raised during stream cleanup propagates (R5, Sol). Reason in the `filtered_stream` docstring; both accepted at R6.

## Carried to G3
- Tests that pin state after a refused burst, lock ownership in the predicate, the staging fallback reference, and the check-only tick through `run()` (R6, both).
- "Goodbye…" and a goodbye followed by an emoji or bracket select no gesture (R6, Sonnet P3).
- Not proven: real direction of height and swing, any hardware behaviour, Python 3.12.
