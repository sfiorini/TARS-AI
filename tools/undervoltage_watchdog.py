#!/usr/bin/env python3
"""Undervoltage watchdog for TARS-AI on Raspberry Pi 5.

Polls `vcgencmd get_throttled` and performs a GRACEFUL poweroff when the 5 V
rail is undervolted for a sustained period, so a weak PSU / sagging battery
causes a clean shutdown (SD card and LiPo safe) instead of a hard brownout
that resets the Pi with no log.

Run as a systemd service (see undervoltage-watchdog.service) as root, so
`systemctl poweroff` needs no sudo.

throttled bitmask (Pi):
  0x00001 under-voltage right now     0x00002 arm freq capped now
  0x00004 currently throttled         0x00008 soft temp limit now
  0x10000 under-voltage has occurred  0x20000 arm cap has occurred
  0x40000 throttling has occurred     0x80000 soft temp has occurred

Config via env: UV_WATCHDOG_INTERVAL (s, default 2),
UV_WATCHDOG_SUSTAINED (consecutive undervoltage reads, default 3),
UV_WATCHDOG_LOG (default /var/log/undervoltage-watchdog.log).
"""
import os
import subprocess
import time

INTERVAL = float(os.environ.get("UV_WATCHDOG_INTERVAL", "2"))
SUSTAINED = int(os.environ.get("UV_WATCHDOG_SUSTAINED", "3"))
LOG = os.environ.get("UV_WATCHDOG_LOG", "/var/log/undervoltage-watchdog.log")
UNDERVOLT_NOW = 0x1


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    try:
        with open(LOG, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def get_throttled():
    try:
        out = subprocess.run(["vcgencmd", "get_throttled"],
                             capture_output=True, text=True, timeout=10)
        return int(out.stdout.strip().split("=")[1], 16)
    except Exception as e:
        log(f"vcgencmd failed: {e}")
        return None


def main() -> None:
    log(f"watchdog start pid={os.getpid()} interval={INTERVAL}s sustained={SUSTAINED}")
    streak = 0
    last = None
    while True:
        v = get_throttled()
        if v is None:
            time.sleep(INTERVAL)
            continue
        if v != last:
            log(f"throttled=0x{v:05x}")
            last = v
        if v & UNDERVOLT_NOW:
            streak += 1
            log(f"UNDERVOLTAGE now (streak {streak}/{SUSTAINED})")
            if streak >= SUSTAINED:
                log("sustained undervoltage - graceful poweroff")
                subprocess.run(["systemctl", "poweroff"])
                return
        else:
            streak = 0
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
