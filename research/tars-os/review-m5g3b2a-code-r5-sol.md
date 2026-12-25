# M5-G3b part 2a code review R5 (Sol)

[P2] A failed voice start can still disarm a newer calibration probe. [maintenance_owner.py:1156](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:1156)

Pause the failed-start handler, abort its voice request, and let a probe reach `observation_pending`. The probe owns the reservation while `_prepared` still points to the old voice request. When the handler resumes, it disarms the probe and leaves it in `observation_pending`. I reproduced this in simulation. Check reservation ownership under the owner lock before requesting disarm, and add the probe to the existing voice and talk regression cases.

[P2] An ordinary voice cancellation can make a later idle stop answer `stopped`. [maintenance_owner.py:825](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:825)

Core publishes the same revocation when it aborts a pending request during ordinary turn cancellation. I delivered that revocation and abort in simulation, then sent the first safety stop after the owner was settled. It answered `stopped` rather than `idle`, which changes the spoken reply and model routing. Carry the stop origin with the revocation, including when the corresponding abort reaches the owner first, and record only withdrawals attributable to a stop. Use “withdrawn” in the generic first-write refusal text because that predicate also sees ordinary aborts.

[P2] A verified stop can leave a withdrawal record for the holder it just stopped. [maintenance_owner.py:2749](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-plan/src/tarsos/maintenance_owner.py:2749)

When revocation arrives while the holder is still live, settle snapshots `recent=False`, then ends the holder and creates a record. The successful settle leaves that record behind. I reproduced a repeat spoken stop disabling a conversation session the operator had re-enabled after the first stop, with the servo idle throughout the repeat. Consume the record for the holder covered by the verified settle, including a record created during that settle. Match the record by identity so a delayed settle cannot clear a newer holder’s record.

All seven focused test files passed. The first-burst ordering, last-point withdrawal test, boot-epoch guard, and voice and talk holder cases passed. I checked the review disarm path by reading it. The checkout stayed clean.

SIGN-OFF: REJECTED — A stale failed start can disarm a newer probe, and withdrawal records can misclassify idle stops.
