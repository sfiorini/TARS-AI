#!/usr/bin/env python3
"""D18 tars-audio CPU / RSS / thermal measurement (reconstructed).

The original script copy under ~/tars-os-test/run/ was deleted by a verifying
`rsync --delete` of the scratch tree; this file reconstructs the documented
procedure (20 s warmup, 8 x 15 s samples = 120 s, /proc/<pid>/stat utime+stime
at 100 Hz, VmRSS, thermal_zone0) so the measurement is reproducible from the
archive. It is NOT byte-identical to the lost original.

Usage on the Pi (from a scratch checkout with the venv active):
    python d18_measure.py 0 1
Each argument is a TARS_WAKE_ALWAYS_ON value measured in its own isolated
audio process (bus.sock, shm, epoch and state under ./run-d18/).

Output: JSON list on stdout, also written next to this script as
d18-measure-results.json (store outside any rsync --delete target).
"""
from __future__ import annotations

import json
import os
import pathlib
import signal
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = os.environ.get("TARS_REPO", str(pathlib.Path.home() / "tars-os-test"))
RUN = HERE / "run-d18"
WARMUP_S = 20
SAMPLE_S = 15
SAMPLES = 8  # 8 * 15 s = 120 s
HZ = os.sysconf("SC_CLK_TCK")


def read_cpu_s(pid: int) -> float:
    fields = pathlib.Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    utime, stime = int(fields[11]), int(fields[12])
    return (utime + stime) / HZ


def read_rss_kb(pid: int) -> int:
    for line in pathlib.Path(f"/proc/{pid}/status").read_text().splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split()[1])
    return 0


def temp_c() -> float:
    raw = pathlib.Path("/sys/class/thermal/thermal_zone0/temp").read_text().strip()
    return round(int(raw) / 1000.0, 1)


def measure(mode: str) -> dict[str, object]:
    RUN.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update(
        TARS_BUS_SOCK=str(RUN / "bus.sock"),
        TARS_AUDIO_SHM_NAME="tars-d18-measure",
        TARS_AUDIO_EPOCH_FILE=str(RUN / "epoch"),
        TARS_STATE_FILE=str(RUN / "state.json"),
        TARS_STT_MODEL_DIR="/nonexistent-d18",
        TARS_SPK_MODEL_DIR="/nonexistent-d18",
        TARS_TAP_ENABLED="1",
        TARS_WAKE_ALWAYS_ON=mode,
    )
    proc = subprocess.Popen(
        [sys.executable, "-m", "tarsos.audio"],
        cwd=REPO,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        time.sleep(WARMUP_S)
        if proc.poll() is not None:
            raise SystemExit(f"audio exited early for mode {mode}: {proc.returncode}")
        cpu0, rss0 = read_cpu_s(proc.pid), read_rss_kb(proc.pid)
        temps: list[float] = []
        for _ in range(SAMPLES):
            time.sleep(SAMPLE_S)
            temps.append(temp_c())
        cpu1, rss1 = read_cpu_s(proc.pid), read_rss_kb(proc.pid)
    finally:
        proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=8)
    cpu_delta = cpu1 - cpu0
    span = SAMPLE_S * SAMPLES
    return {
        "mode": f"TARS_WAKE_ALWAYS_ON={mode}",
        "span_s": span,
        "cpu_s": round(cpu_delta, 2),
        "pct_one_core": round(100.0 * cpu_delta / span, 2),
        "rss_start_kb": rss0,
        "rss_end_kb": rss1,
        "temps_c": temps,
    }


def main() -> None:
    modes = sys.argv[1:] or ["0", "1"]
    results = [measure(m) for m in modes]
    text = json.dumps(results, indent=2)
    (HERE / "d18-measure-results.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
