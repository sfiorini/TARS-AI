# M6 P2 — R1 subq-savant (max)
Scope `a8f872d..dfeeae6`. **SIGN-OFF: REJECTED** — P0 + P1 + many P2/P3 (merged with iceman-contributor R1).
P0: PWM encoding inverted (ON=tick/OFF=4096−tick → width 4096−2*tick ≈ 15–19 ms; correct ON=0/OFF=tick;
width tests semantic). Linux write_burst two transactions (must be one 41-byte write or true I2C_RDWR;
docs claim mismatch).
P1: burst order assumes JOINT_NAMES index == cal.channel (remap drives wrong servo / >9 undriven; build
by cal.channel + restrict channels 0–9 or support 16ch); PowerSequencer writes nothing (no staged
energisation; left/right_height grouped in arms not legs; first burst all 10); clean_stop ON=0/OFF=0
not FULL_OFF bit (OFF_H bit4 0x1000), not exception-safe (early fail skips remaining arms + SLEEP,
masks original fault).
P2: init writes PRESCALE while awake (needs SLEEP→PRESCALE→MODE2→wake→500µs; sim models sleep gate;
reset inject should reset all regs; test reset-reinit restores 121); throttle poll runs on RT loop +
result discarded (worker thread + act on it or reword); no INA260 reader/signed conversion (plan
requires; implement minimal reader or record deferral); requires treats joints as allowlist vs design
precondition semantics (rename allowed_joints or resolve preconditions); loop catch-up emits burst storm
after overrun (resync next_t=now+period, drop missed frames); INA260 NaN/inf silently disables checks;
fd never closed; sim friendliness (PRESCALE sleep gate, reset all regs, full-on/off bits).
P3: ServoLoop defaults to VirtualClock in prod code (require explicit or default monotonic);
set_sched_fifo int vs os.sched_param + TypeError not caught + local SCHED_FIFO shadow; tests: gate
variance accept (0x21) / MODE2 exact reject, clean_stop legs unchanged, replace tautological width
test; docs/STATE counts stale (1851/6) and "atomic I2C_RDWR/20 Hz INA260" overclaims.
