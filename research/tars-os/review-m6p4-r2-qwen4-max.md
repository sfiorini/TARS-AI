# M6 P4 R2 delta — qwen4-max: REJECTED (1 P2, 2 P3)
Verified R1 findings closed (throttle mask, fault propagation exit4/5, READY/feeder, ownership lock+atomic combined reads, flock lifecycle/health cadence 0.5s vs 3s OK, bounded histories, reconnect fresh client, join timeout, INA260 unwire, trigger final clip); 12 probes + 5 spot mutations.
P2: hourly doctor live probe holds exclusive servo flock; concurrent tars-servo startup exits 5 → parked permanently (Persistent=true timer catch-up at boot overlaps). Fix bounded retry acquire 2–5 s in _run (50–100ms backoff) or make exit 5 restartable under 5/60; regression foreign short-held lock → servo starts.
P3: historical throttle bits logged INFO every 1s poll → ~86k lines/day spam; log once per value transition/startup.
P3: doctor snapshot identity recheck fails intermittently (health republishes 0.5s) → accept newer snapshot with matching pid/session/boot+age ≤max instead of byte identity; keep failing owner change/staleness.
Deferred out of scope: decode_effect malformed frame returns None treated as EOF; kill(pid,0) zombie window ≤3s; manual doctor without XDG_RUNTIME_DIR.
