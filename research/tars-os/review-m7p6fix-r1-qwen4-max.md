# M7 P6 wake-only fix R1 — qwen4-max: REJECTED (1 P2, 1 P3)
P2: epoch→absolute hit mapping unpinned — all ScriptedWake hits block-aligned (e==fed), never
OwnerSpotter.push's mid-chunk e<fed; dropping base+e / armed fed increment / always-on fed
increment all survive 13/13. Docs P6 §1 falsely state "spotter reports hits at end-of-fed-stream".
Need mid-block-hit, second-hit-after-cooldown, expiry-with-always-on-fallthrough tests + doc fix.
P3: 300 ms wake-tail guard bounds immunity; >300 ms tail could still open a turn; record bound
as residual/limitation. (Live tail measured ~128 ms.)
