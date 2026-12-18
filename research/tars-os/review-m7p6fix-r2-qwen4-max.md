# M7 P6 fix R2 delta — qwen4-max: REJECTED (1 P3 doc sub-item; code/tests verified)
Verified P1 ack protocol, P2 epoch pins, guard pins, all claims; 6 extra mutations killed.
P3 blocking: plan §1 :904 still said "spotter reports hits at end-of-fed-stream" while R1 record
claimed wording updated (fixed in a4899ca).
Deferred P3s: superseding PlayAck audible start delayed ~300 ms by uninterruptible ack wait
(measured vs base, bounded tail-guard class); no pin for guard arming before AudioNotReady
early return (defense-in-depth closed by teardown).
