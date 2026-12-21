# M6 P8 P3 R3 delta — gpt-6.3-astra (medium): REJECTED (2 P0)
P0 active PWM after lease expiry: _step checks expiry then blocking sensor reads; simulated 200ms lease + 60ms first-active-frame read emitted PWM at 211ms without faulting. Recheck live expiry immediately before active PWM write and disarm/fault on expiry.
P0 delayed transient INA260 error bypasses startup gap fence: gap check only after successful reads; first read blocked 201ms then OSError authorized burst at 201.5ms (next stage too late). Enforce freshness on error path before output authorization.
