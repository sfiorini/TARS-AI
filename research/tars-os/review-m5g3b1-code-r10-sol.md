# Code review G3b1 R10 (Sol)

Round 10 review of `871c428` against `20c5c7e` found two P3s and no blocking findings.

- [P3] A finished sequence can still mask the probe’s expiry wording. I reproduced this by preparing and aborting a sequence, starting a probe, expiring its lease, and issuing `disarm`. The probe held the reservation, but the retained sequence made the reply say `operator lease expired`. Choose the wording from the current holder and add this sequence-to-probe case to the regression test. [maintenance_owner.py:2661](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2661)
- [P3] The late-readback tests still pass without the status poll they’re meant to exercise. I removed that poll in memory and both rows passed. Inside the readback wrapper, assert that `status()` has recorded the original write error on the holder and latch while `disarm_failed` is still false. The staging protection rows now make those checks. [test_m5g3b1_outcomes.py:834](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/tests/test_m5g3b1_outcomes.py:834)

The round 9 throttle finding is closed in both product paths. The tests exercise an earlier positive reading followed by a timeout at the frame and power-stage checks. The delta changes diagnostic text only. Protection decisions, state transitions, releases, disarms, and lock acquisitions are unchanged. The outcome check now includes raised abort text and Stop answers, and the source scan limits the exemption to the single servo definition.

All 93 tests across the three changed test files passed in simulation. The checkout remained clean.

SIGN-OFF: APPROVED — both throttle paths report the combined cause correctly, with only P3 wording and test gaps remaining.
