# M6 P6 fix #2 R1 — gpt-6.3-astra (medium): REJECTED (1 P1, 1 P2, 1 P3)
P1 debounce defeated by back-to-back reads: startup counts same transient 3x in <1ms; runtime while-loop replays missed 50ms slots back-to-back → single 2.6A transient faults. Fix distinct sampling intervals across startup/runtime, skip missed deadlines, hard ceiling/battery every read; virtual-clock repros.
P2 initial INA260 probe reading discarded before monitor construction; hard-ceiling probe (4.0A) then 0.1A bypasses safety/telemetry. Preserve/evaluate probe through startup safety+telemetry; test.
P3 L41 wrongly says arms-only fix undeployed (was deployed/retested db72092; only fix #2 pending).
