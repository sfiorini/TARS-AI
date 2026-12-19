# M6 P4 R3 delta — qwen4-max: APPROVED (1 P3 documented trade-off)
Verified all 6 R2 fixes (stop threading.Event + signal callback, stage async probes/fail-safe,
I2C completed==2, lock retry 3s/50ms, historical log transition dedupe, doctor newer-snapshot
recheck); 6 mutations independently killed; focused 477/2.
P3 accepted/document: slow stage probe >75ms gap → safe fault/exit 4 (parked) under transient load;
documented; optional measure probe latency under load during P6 hardware session.
