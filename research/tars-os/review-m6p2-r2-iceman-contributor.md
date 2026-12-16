# M6 P2 R2 delta — iceman-contributor-free (high): REJECTED (1 P3)
All 11 R1 findings FIXED; throttle off-loop/act verified PARTIAL: async real completion acted on
one poll interval late (check only ran when poll returned True); sync path double-called source.
New P3 recommendation: check every frame, sync single-call, deferred async test.
