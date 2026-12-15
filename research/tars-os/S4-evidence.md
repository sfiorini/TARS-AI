# S4 evidence — full-system load on the Pi 5 (8 GB, active cooler fitted)

All real components running concurrently, sampled every 3 s. **Active cooling confirmed present and
working:** `pwm-fan`, 4 cooling states, 5 000–8 700 RPM observed, idle 59.3–59.8 °C.

## Final measurement (warm processes, paced to real time)

Three long-lived processes — STT+wake word, TTS, servo — plus continuous AEC'd playback and capture.
Models loaded once; audio consumed at 1× real time (10 wake-word passes and 11 STT decodes in 80 s).

| Metric | Value |
|---|---|
| **Peak temperature** | **77.4 °C** (fan 8700 RPM) |
| Peak memory | **1313 MB / 8062 MB** |
| Load average | 2.38 |
| Throttled | `0x0` (none) |
| Servo loop | mean **20.00 ms**, **max 33.66 ms**, 4000 frames |
| Throughput | 11 STT decodes, 10 wake passes, 8 TTS synths |

## What holds, what does not

- **Memory is comfortable.** ~1.3 GB of 8 GB with STT, wake word, TTS, AEC, servo and the audio graph
  all resident. The plan's local-LLM-vs-Parakeet trade is arguing over a resource with 6 GB spare —
  both would fit.
- **Thermal is the real constraint.** 77.4 °C with the fan near maximum. Throttling begins around
  80–85 °C, so sustained conversation has roughly **3–7 °C of margin**. Nothing throttled, but this is
  the number to watch, not RAM.
- **The servo loop needs RT priority to be trustworthy.** Mean period was exactly 20.00 ms, but **one
  frame stretched to 33.66 ms** — a 68 % overrun. Without `SCHED_FIFO` (which this box does not grant;
  no `/etc/security/limits.d` entry) the loop yields to Python and ONNX work. The design already
  requires `LimitRTPRIO` plus the `limits.d` grant; S4 shows what happens without it: a visible jerk
  roughly once a minute.

## Measurement defects found and fixed during this spike (all in my harness)

1. **Subprocess spawning dominated the first two profiles.** 1765 TTS spawns and 1537 wake-word passes
   in 90 s measured Python startup, not the robot: 76.8 °C / loadavg 4.02. Warm and paced: 77.4 °C but
   loadavg 2.38 with all real work done.
2. **The first warm run silently measured nothing.** Two workers failed to import (`sys.path` when
   running from `/tmp`) and their summaries never printed because they ran to 95 s while sampling
   stopped at 90 s. The 70.8 °C "warm result" was TTS + servo + audio only.
3. **The servo period looked degraded (24.2 ms) for arithmetic reasons.** The worker slept a full 20 ms
   *after* each 3.8 ms I2C burst, so ~24 ms was by construction. With absolute scheduling it returns to
   20.00 ms mean — and the real finding (the 33.66 ms outlier) only became visible afterwards.

## Recommendation

1. **Grant RT priority** (`/etc/security/limits.d/99-tars.conf`: `rtprio 95`, `memlock unlimited`) and
   assert it in `tars-doctor`; re-run the servo trace under load to confirm the 33 ms outlier disappears.
   This is the single highest-value reliability fix for motion.
2. **Keep the fan.** Thermal margin is 3–7 °C; a hot room in summer could close it. Do not remove or
   undervolt the cooler, and log `get_throttled` so a throttling event is never mistaken for a software
   bug.
3. **Do not spend effort on RAM.** Reserve that effort for thermal and scheduling.

## RT priority: measured before/after (this closes the servo question)

Same 50 Hz loop, same concurrent whisper load, only the scheduler differs.

| Condition | frames | mean | p50 | p99 | **max** |
|---|---|---|---|---|---|
| default (`SCHED_OTHER`) | 4000 | 20.00 ms | 20.00 | — | **33.66 ms** |
| **`SCHED_FIFO` 75 via `chrt`** | 3000 | 20.00 ms | 20.00 | **20.18** | **20.26 ms** |

A **96 % frame overrun collapses to 1 %**. This is the empirical justification for the design's
`LimitRTPRIO` requirement, and it means motion smoothness is a scheduling problem, not a language one.

Granted permanently and verified in a fresh login session (`ulimit -r` = 95, `ulimit -l` = unlimited):

```
/etc/security/limits.d/99-tars.conf   # tars  - rtprio 95 / memlock unlimited / nice -10
/etc/security/limits.d/98-tars-user.conf   # stefano - rtprio 95 / memlock unlimited
```

## Deployment detail discovered here

**There is no `tars` user on this machine.** The robot's account is **`stefano`** (uid 1000, groups
include `i2c`, `audio`, `gpio`). The design document's units say `User=tars`, which would fail on this
image; either the units run as `stefano`, or a `tars` account must be created first. Recorded so the
M1 deployment task does not discover it the hard way.

---

# CORRECTIONS after Astra's spike review

## S4 FAILS its own gate — status is "failed / incomplete", not "complete"

- **77.4 °C measured against a <75 °C ceiling.** The gate is not met.
- The harness **omits much of the defined workload**: Silero VAD, Smart Turn, CAM++, the TTS DSP chain,
  the embedder, display, FastAPI, motion layer mixing, and INA260. STT and wake-word ran **serially on
  prerecorded audio**, not concurrently with live capture.
- `free -m` is **system** memory, not per-process; load average cannot establish that a core is free.
- Workers ran 80 s while sampling ran 90 s, so component summaries printed but the fan value is the
  last sample, not necessarily the value at peak temperature.

## RETRACTED: "96 % overrun collapses to 1 %" — the comparison is confounded

The two runs differ in workload, duration and privilege: 4000 vs 3000 frames, the first harness
silently retries without RT, the second omits Piper, KWS and the playback/capture workload, and its
background worker's success is not asserted. The correct arithmetic from the two observed maxima is
**68.3 % → 1.3 %**, not 96 % → 1 %.

`SCHED_FIFO 75` remains a **candidate**, not a proven fix. It needs an interleaved A/B with identical
workers, verified policy, equal durations and frame traces. One maximum also cannot establish a
"once per minute" jerk rate.

## RT grant now verified in *service* context (fixes the earlier false PASS)

The original "RT PASS" was a **login-shell** result: `/etc/security/limits.d` reaches login shells only, and
a user service measured `rtprio (0,0)` / memlock 8 MB there (`EPERM` / `ENOMEM`) — so the grant the design
depended on was not in effect for the units that need it.

Installed `/etc/systemd/system/user@.service.d/99-tars-rt.conf` (`LimitRTPRIO=95`, `LimitMEMLOCK=infinity`)
with `systemctl daemon-reload`. A **new transient user service** then reported:

```
ulimit -r → 95
ulimit -l → unlimited
```

`tars-doctor` now labels every RT/memlock result with its context (`INVOCATION_ID`), so a login-shell result
is printed as "NOT service-verified" rather than as a pass.

## RT grant — CORRECTED verification (after reboot, in the right context)

My first "it's live" claim was measured with `systemd-run --user --scope`, which **inherits the caller's
environment** — i.e. the login shell. The correct probe is a transient **service**, spawned by the user
manager. Measured distinctions:

| context | RTPRIO | MEMLOCK |
|---|---:|---|
| login shell | 95 | unlimited |
| transient **scope** (what I first measured) | 95 | unlimited |
| running user manager, before restart | 0 | 8 MiB |
| transient service, before restart | 0 | 8 MiB |

`daemon-reload` updates unit configuration but **not** the running manager's hard limits. After a reboot,
`/proc/<manager>/limits` shows `Max realtime priority 95` / `Max locked memory unlimited`, and a transient
service reports `rtprio=95 memlock=unlimited`. `tars-doctor` run as a service now prints
`PASS rt_priority … [service context (INVOCATION_ID present)]` and
`PASS memlock … and mlockall succeeded [service context …]`.

**Lesson:** a scope inherits the shell; only a service is spawned by the manager. Verifying a service
capability from a scope is not a weaker check — it is a check of something else.

---

# ADDENDUM (2026-12-15, M2 P6) — thermal rerun on the real M2 workload

Full numbers in `M2-P6-evidence.md` §4 (harness `p6_soak.py`/`p6_run.sh`
beside it). Headline, same gates as §CORRECTIONS above:

- Real 3-process M2 stack (core + real OmniRoute LLM, audio with
  Silero + whisper base.en + CAM++ + armed wake spotter, tts warm
  Piper + DSP), 29 conversation turns over 482 s, clips through
  the speaker→mic path: **peak 70.3 °C (< 75 °C gate PASSED this
  run)**, second-half median 63.7 °C.
- `get_throttled` = `0xe0000` in every sample, unchanged during
  the run (history bits since boot; current bits 0 — no throttle
  event during the load).
- MemAvailable min 5987 MB / 8062 MB; per-process VmHWM plateaus
  core 66 MB, audio 615 MB, tts 286 MB (all under MemoryMax=1G).
- Combined CPU median 28 %, p95 81 %, max 161 % of 400 % → at
  least one core free even at the peak sample.

Caveats carried from the original S4: load is clip-paced turns
(~1 per 17 s), not continuous synthesis; verdict log lines were
not captured (no user journal on this image). The original
"77.4 °C FAIL" verdict above stands for that measurement; this
addendum is a new measurement on the shipped workload, not a
retraction of it.
