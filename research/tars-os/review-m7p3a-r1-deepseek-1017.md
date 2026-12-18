# M7 P3a R1 — deepseek-v4.1-flash-1017: REJECTED (2 P2 + 8 P3)
P2: unverified search_types filter can fail 100% direct searches (fail-open/drop + tests + live vocabulary); discovery shares
8s search budget and runs in auto-select empty mode (slow GET fails search with 0 POSTs; skip discovery when empty, own
sub-budget, swallow timeout, stalled-discovery test).
P3s: catalog ids non-regex silently dropped; fetch unknown-id dead branch/unvalidated; screenshot format unrepresentable
(drop/map); empty include/exclude forwarded; plan overstates fetch URL allow/deny (L28 deferral); present-but-empty base_url/
provider env silently defaults; test gaps; qwen4 octal/retain-catalog/whitespace/docstring/redaction/lock.
