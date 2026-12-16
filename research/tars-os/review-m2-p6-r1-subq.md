# M2 P6 — round 1 review, pi/opencode-go/subq-savant-1.4-free (thinking max)

Scope `943ea49..be3f580`. Independently verified +18 red-first; raw Pi harness data cross-checked
over ssh. **SIGN-OFF: APPROVED** (no P1; P2/P3 corrections below; Hydrogen's P1 pending in merge).

## Findings
- [P2] Thermal/CPU stats computed over append-accumulated multi-run file — 127 rows from 3 runs;
  recorded run = last 95 rows: start 63.1°C (60.9 is first aborted), MemAvailable min 5993 MB (5987
  earlier), CPU median 31.6% (28% whole file). Peak 70.3 / VmHWM reproduce → <75°C gate survives.
  Fix: truncate per run, recompute, correct numbers.
- [P2] "Locked-turn outlier" is not an outlier — 20 tap turns distribution [425…7677], median 1673;
  8 other taps 4.3–7.7 s; "STT decode under sampler contention" applies to taps generally or not at
  all. (And Hydrogen: >4 s single-pass STT cannot reach THINKING (TRANSCRIBE_MS=4000) → likely
  GATING→LISTENING→GATING resume cycles from long clips being measured as one GATING→THINKING.)
  Report distribution, not one turn.
- [P3] Tail guard can swallow a short real follow-up (burst fully inside 250 ms) — with TtsDone now
  tail-honest, the guard largely double-covers; shorten/remove or state the minimum utterance lost.
- [P3] EoS→first audio ≈3.0 s is ~0.8–1.0 s over design §5.5 budget (owner 600 ms pause adds
  ~360 ms); record measured chain as new baseline / update §5.5.
- [P3] "Zero spurious turns" has no criterion; effects.jsonl shows extra accepted turns from
  8.54 s clips outlasting the turn; reword: all 29 requested turns succeeded, no rejected/expired
  turn; keep the verdict caveat.
- [P3] Reboot-persistence exit criterion remains open (units not installed) — record explicitly.
- [P3] P6b abort test doesn't exercise post-EOF branch (aborts before iteration).
- [P3] systemd_units hard FAIL on non-systemd hosts; document units+code deploy ordering.
