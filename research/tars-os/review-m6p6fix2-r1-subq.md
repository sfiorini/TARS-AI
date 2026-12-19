# M6 P6 fix #2 R1 — subq-savant-1.4-free (fallback): APPROVED (6 P3)
P3 catch-up INA260 reads duplicate same conversion in debounce (same root as astra P1; read at most one sample/frame during catch-up; distinct timestamp counter; late-frame test).
P3 env threshold 4.0 == hard ceiling makes sustained path unreachable; cap below ceiling/reject equal/document.
P3 session-cumulative peak/min cannot support per-gesture calibration; document one-gesture-per-run or per-gesture reset; spurious finite sample warning.
P3 L41 wording contradiction.
P3 unsupported "5 A supply rating" claim in deployment/plan; cite or drop/unverified.
P3 no direct tests for non-finite telemetry filtering + hard-ceiling fault log fields.
