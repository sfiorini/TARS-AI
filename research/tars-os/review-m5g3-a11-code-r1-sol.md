# Code review A11 R1 (Sol)

[P2] [docs/deployment.md:1932](/Users/stefano/Projects/TARS-OS/docs/deployment.md:1932) omits changes to the models behind a route from the retest triggers. The gateway could replace the primary or fallback model while `auto-fast-free` and `llm.model` stay the same, and an operator following the guide could skip the required rerun. Explicitly include changes to the route’s models, record that the current fallback remains unqualified under A7, and point to the §3 Pi scratch acceptance procedure for reruns.

The code change matches A11’s scope. The emotion tests passed (259), with the prior assertions preserved. The exact-set test rejected all six in-memory mutations, covering removal of either disabled label and addition of each proven label. The documented figures, owner exception, and absence of install or motion authorization match the plan. I found no active code, script, test, or documentation that assumes only `excited` is disabled.

SIGN-OFF: REJECTED — The deployment guide omits a required acceptance rerun trigger.
