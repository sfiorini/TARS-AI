# M6 P5 R2 delta — qwen4-max: REJECTED (1 P2, 2 P3)
Verified R1 fixes substantively real (pose allocation, canonical reference, additive preview vs mixer, shared serialization, CSS flow, drafts, quota, dir-fd writes, three.core sha, pins).
P2 fd leak os.scandir(os.dup(fd)) (20 GET +60 fds, 20 PUT +40 fds; no fd stability test).
P2 case-variant INDEX.HTML bypasses CSP/XFO block on case-insensitive FS (macOS).
P3 preserve-all pose allocation grows orphan poses every save until 1MB cap (bounded 413; future ownership/GC pass).
