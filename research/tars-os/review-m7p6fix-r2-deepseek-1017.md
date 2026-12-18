# M7 P6 fix R2 delta — deepseek-v4.1-flash-1017: APPROVED (2 P3 docs, non-blocking)
Re-ran full laptop 2778/7, focused 34, 7 mutations killed; cleared AckDone exactly-one
paths, boot gate, reducer relay no-world-mutation, guard newest-wins/decay/teardown/bound,
== source check, test authenticity.
P3s: plan §1 stale end-of-fed-stream sentence + closure claim; L37/tts-channel understated
missing-AckDone as latency — a lost AckDone costs that one turn (NO_SPEECH 4 s before 12 s
bound), next wake clean. Both fixed in a4899ca.
