# C3b code review R3 (Sol)

[P2] A failed user-turn index write can make “forget” hide an unrelated reply. [core.py:1674](/private/tmp/claude-501/-Users-stefano-Projects-TARS-AI/62496bf4-24ae-4530-b94f-e0d614b60a22/scratchpad/wt-c3b/src/tarsos/core.py:1674)

I reproduced this with a single SQLite index-write failure. The owner says “I like jasmine tea” and taps again before TARS answers. The next statement, “I moved to Dallas,” fails to index, so its user row rolls back. TARS’s reply, “How do you like Dallas?”, still gets indexed. When the owner confirms “Forget that I like jasmine tea,” the forget transaction sees the Dallas reply as the next stored turn and switches its index row off. The Dallas location is also lost. With the previous insert sequence, the Dallas user row survived, the forget reader learned the location, and the Dallas reply stayed active.

Keep successful turn-and-index writes atomic. On a recoverable index failure, preserve a non-recallable user row for turn ordering and defer indexing. If the user row cannot be saved, keep its reply out of recall.

The round 2 fixes, the round 3 fixes, and the outcome test files passed. I also checked 240 two- and three-statement automatic preference and location cases through consolidation and the forget reader. FG45 remains and FG45b adds reducer-driven replacement. The existing timing assertion was relaxed from 1.0 to the agreed 1.5 seconds. The checkout stayed clean.

SIGN-OFF: REJECTED — A failed user-turn index write can cause a confirmed forget to hide an unrelated reply.
