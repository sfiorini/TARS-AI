# M6 P5 R1 — qwen4-max: REJECTED (2 P2, 6 P3)
Verified auth matrix/traversal/shipped read-only/caps/offline wiring/XSS/token/no-hardware boundary; 5 mutation kills; wheel fine.
P2 vendored three.core.js differs from official npm tarball by one byte (whitespace) while THIRD-PARTY claims exact upstream + hash → re-vendor upstream bytes (sha256 613e370f…) and update hash.
P2 blend "add" authoring preview/save diverges from production mixer semantics (zero-based offsets, hold omit, no reference baked); implement additive semantics or disable add.
P3 missing pins for symlink refusal/duplicate keys/non-finite/415/list caps/override 503s (mutations survive).
P3 duplicate /studio/assets/index.html path lacks CSP/XFO.
P3 list vs GET resolution inconsistent for corrupt/dangling shipped stems (list shows user entry; GET loads shipped-first 422/404).
P3 client data-loss edges: repeat blocks flattened on load/save; pose prefix deletion; stale timeline on clip-less load.
P3 atomic-save nuances: concurrent PUT 201 race; no parent-dir fsync; stale .studio-*.tmp debris counts against list cap.
