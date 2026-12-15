"""M2 P6 live soak + thermal harness (Pi, test copy, transient units).

Runs the REAL 3-process stack (tars-core + tars-audio + tars-tts)
from ~/tars-os-test as transient systemd user units with
Type=notify + WatchdogSec=10 (the P6 unit shape, no install over
the deployed units in ~/TARS-OS), isolated bus/tts sockets, state,
generation, sample-clock shm/epoch under ~/tars-p6-run. Models are
read from the deployed ~/TARS-OS/models (read-only). The deployed
live units are stopped for the run and restarted afterwards
(wrapper + this script's finally both attempt the restart).

Stimulus: owner clips ~/tars-spike/session4/u_*.wav played with
pw-play to the RAW USB sink (room -> mic path, as in the P5b live
run; no live speaker). Turn 1 is a Tap; follow-ups are clips
played 0.4 s after FOLLOW_UP publishes. After 10 clip-turns the
script keeps tapping turns until THERMAL_TARGET_S of load has
elapsed, sampling SoC temp / throttled flags / per-process CPU
ticks + VmHWM / MemAvailable every 5 s. Finally ModeSet(LOCKED)
via the bus: a tap turn must go TtsDone -> IDLE with no FOLLOW_UP.

Outputs ~/tars-p6-run/result.json (+ effects.jsonl, thermal.jsonl,
journals). Rule-(a) verdict proof is parsed from audio.log into
result.json (AnchorSet/GateResult are bus EVENTS, never broadcast
as effects -- decode_effect rejects them, so an effect observer
can never see them; round-2 Fix 4 removed those dead branches).
Barge-in is OFF (0b gates failed): this harness makes
no barge-in claim; NOT MET is reported from S1b evidence.
"""
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
RUN = HOME / "tars-p6-run"
TEST = HOME / "tars-os-test"
# Interpreter = DEPLOYED venv (it carries the piper-tts extra;
# the test venv does not -- same choice as p5a_e2e.py). The CODE
# under test is still the test copy: PYTHONPATH=~/tars-os-test/src
# wins over the venv's installed package.
PY = str(HOME / "TARS-OS/.venv/bin/python")
RAW_SINK = ("alsa_output.usb-Solid_State_System_Co._Ltd._USB_PnP_"
            "Audio_Device_000000000000-00.analog-stereo")
CLIPS = sorted((HOME / "tars-spike/session4").glob("u_*.wav"))
THERMAL_TARGET_S = 480.0
UNITS = {"core": "tars-p6-core", "audio": "tars-p6-audio", "tts": "tars-p6-tts"}
DEPLOYED = ["tars-core", "tars-audio", "tars-tts"]

sys.path.insert(0, str(TEST / "src"))
from tarsos.bus import BusClient  # noqa: E402
from tarsos.domain import Mode, ModeSet, PublishState, Tap  # noqa: E402

T0 = time.monotonic()


def rel():
    return round(time.monotonic() - T0, 3)


def sh(*args, timeout=30):
    return subprocess.run(args, capture_output=True, text=True,
                          timeout=timeout, check=False)


def unit_show(unit, props="ActiveState,MainPID,NRestarts,Type,WatchdogUSec"):
    out = sh("systemctl", "--user", "show", unit, f"--property={props}",
             "--no-pager", timeout=15).stdout
    return dict(line.split("=", 1) for line in out.splitlines() if "=" in line)


def start_unit(key, module, extra_env):
    unit = UNITS[key]
    env = {
        "PYTHONPATH": str(TEST / "src"),
        "XDG_RUNTIME_DIR": "/run/user/1000",
        "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
        "MALLOC_ARENA_MAX": "2",
        "TARS_BUS_REQUIRE_SEQPACKET": "1",
        "TARS_BUS_SOCK": str(RUN / "bus.sock"),
        "TARS_TTS_SOCK": str(RUN / "tts.sock"),
        "TARS_SECRETS_FILE": "/etc/tars/secrets.toml",
        "TARS_AUDIO_SHM_NAME": "tars-p6-clock",
        "TARS_AUDIO_EPOCH_FILE": str(RUN / "audio-epoch"),
        # Audio stamps events with the boot_generation read from
        # core's state file ($TARS_STATE_FILE) -- without this it
        # reads the deployed core's stale file and every event is
        # stale-dropped by the test core (found by harness debug).
        "TARS_STATE_FILE": str(RUN / "state.json"),
    }
    env.update(extra_env)
    # Round-1 Fix 3(a): this image has no user journal, so the old
    # `journalctl --user` dump captured nothing (rule-(a) verdict
    # proof lost). Send unit output to per-unit files under RUN;
    # the audio log then carries per-turn speaker_verdict lines.
    log_file = f"file:{RUN}/{key}.log"
    argv = ["systemd-run", "--user", f"--unit={unit}", "--collect",
            "-p", "Type=notify", "-p", "WatchdogSec=10",
            "-p", "TimeoutStartSec=90", "-p", "Restart=on-failure",
            "-p", "RestartSec=2", "-p", "MemoryMax=1G",
            "-p", f"StandardOutput={log_file}", "-p", f"StandardError={log_file}",
            "-p", f"WorkingDirectory={TEST}"]
    for k, v in env.items():
        argv.append(f"--setenv={k}={v}")
    argv += [PY, "-m", module]
    r = sh(*argv, timeout=30)
    print(f"START {unit} rc={r.returncode} {r.stderr.strip()[:200]}", flush=True)
    if r.returncode != 0:
        raise RuntimeError(f"systemd-run {unit} failed: {r.stderr[:500]}")


def stop_units():
    for unit in UNITS.values():
        sh("systemctl", "--user", "stop", unit, timeout=60)
    for unit in DEPLOYED:
        sh("systemctl", "--user", "start", unit, timeout=60)


def restart_deployed():
    for unit in DEPLOYED:
        r = sh("systemctl", "--user", "start", unit, timeout=60)
        print(f"RESTART deployed {unit} rc={r.returncode}", flush=True)


class Obs:
    def __init__(self):
        self.effects = []
        self.cursor = 0

    async def wait_any(self, names, timeout=60.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            while self.cursor < len(self.effects):
                e = self.effects[self.cursor]
                self.cursor += 1
                if e.get("state") in names:
                    return e
            await asyncio.sleep(0.01)
        tail = [e for e in self.effects[-8:]]
        raise AssertionError(f"timeout waiting {names}; tail={tail}")

    def states_since(self, idx):
        return [e["state"] for e in self.effects[idx:]
                if e["type"] == "PublishState"]


def parse_audio_log(path):
    """Parse tars-audio `speaker verdict:` lines from audio.log
    (the rule-(a) proof; AnchorSet/GateResult never reach the bus
    observer -- they are Events, not effects). Returns verdict
    counts + per-verdict records + match similarity stats.
    Missing/unreadable log -> counts empty, records []."""
    import re
    import statistics

    verdict_re = re.compile(
        r"speaker verdict: (\w+) confident=(\w+) sim=(\S+) "
        r"voiced_ms=(\d+) anchor_v=(\d+)")
    unknown_re = re.compile(
        r"speaker verdict: unknown \(embedder=(\w+) anchor=(\w+) "
        r"anchor_active=(\w+) voiced_ms=(\d+)\)")
    records = []
    counts = {}
    sims = []
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:
        lines = []
    for line in lines:
        m = verdict_re.search(line)
        if m:
            verdict, confident, sim, voiced_ms, anchor_v = m.groups()
            rec = {"verdict": verdict,
                   "confident": confident == "True",
                   "sim": None if sim == "n/a" else float(sim),
                   "voiced_ms": int(voiced_ms),
                   "anchor_v": int(anchor_v)}
            records.append(rec)
            counts[verdict] = counts.get(verdict, 0) + 1
            # match-only similarity stats (round-3 P3): mismatch and
            # grey-zone unknown lines must not leak into sim_min/median/max
            if verdict == "match" and rec["sim"] is not None:
                sims.append(rec["sim"])
            continue
        m = unknown_re.search(line)
        if m:
            embedder, anchor, anchor_active, voiced_ms = m.groups()
            records.append({"verdict": "unknown", "confident": False,
                            "sim": None, "voiced_ms": int(voiced_ms),
                            "anchor_active": anchor_active == "True",
                            "embedder": embedder == "True",
                            "anchor": anchor == "True"})
            counts["unknown"] = counts.get("unknown", 0) + 1
    summary = {"counts": counts, "records": records,
               "match_confident": sum(
                   1 for r in records
                   if r["verdict"] == "match" and r["confident"])}
    if sims:
        summary["sim_min"] = min(sims)
        summary["sim_median"] = statistics.median(sims)
        summary["sim_max"] = max(sims)
    return summary


async def main():
    RUN.mkdir(exist_ok=True)
    for p in ("bus.sock", "tts.sock", "state.json", "boot-generation",
              "audio-epoch"):
        (RUN / p).unlink(missing_ok=True)
    effects_path = RUN / "effects.jsonl"
    effects_path.write_text("")
    # Round-1 Fix 3(b): thermal.jsonl used to APPEND across runs
    # (127 rows from 3 runs; stats were computed over the pile).
    # Truncate per run, like effects.jsonl.
    (RUN / "thermal.jsonl").write_text("")
    for _key in UNITS:
        (RUN / f"{_key}.log").unlink(missing_ok=True)
    marks, turns, thermal = [], [], []
    clip_iter = iter(CLIPS * 4)

    def mark(label, **kw):
        m = {"label": label, "t": rel(), **kw}
        marks.append(m)
        print("MARK", m, flush=True)

    # --- thermal sampler -------------------------------------------------
    def _collect_row():
        row = {"t": rel()}
        try:
            row["temp"] = sh("vcgencmd", "measure_temp", timeout=5).stdout.strip()
            row["throttled"] = sh("vcgencmd", "get_throttled", timeout=5).stdout.strip()
            row["mem_avail_kb"] = next(
                ln.split()[1] for ln in Path("/proc/meminfo").read_text().splitlines()
                if ln.startswith("MemAvailable"))
            row["procs"] = {}
            for key, unit in UNITS.items():
                info = unit_show(unit, "MainPID")
                pid = int(info.get("MainPID") or 0)
                if pid <= 0:
                    row["procs"][key] = None
                    continue
                stat = Path(f"/proc/{pid}/stat").read_text().split()
                status = Path(f"/proc/{pid}/status").read_text()
                hwm = next((ln.split()[1] for ln in status.splitlines()
                            if ln.startswith("VmHWM:")), None)
                row["procs"][key] = {
                    "pid": pid, "cpu_ticks": int(stat[13]) + int(stat[14]),
                    "vmhwm_kb": int(hwm) if hwm else None}
        except Exception as exc:  # sampler must never kill the run
            row["error"] = repr(exc)
        return row

    async def sampler(stop_evt):
        while not stop_evt.is_set():
            # Round-1 Fix 3(a): the probe block runs 5 synchronous
            # subprocesses; run it in a thread so the observer loop
            # is never blocked (the old inline sampler stalled the
            # loop for the >=4 vcgencmd/systemctl calls each 5 s).
            row = await asyncio.to_thread(_collect_row)
            thermal.append(row)
            with open(RUN / "thermal.jsonl", "a") as fh:
                fh.write(json.dumps(row) + "\n")
            try:
                await asyncio.wait_for(stop_evt.wait(), timeout=5)
            except asyncio.TimeoutError:
                pass

    # --- deployed stack down (mic/sink ownership), test stack up ----------
    for unit in DEPLOYED:
        sh("systemctl", "--user", "stop", unit, timeout=60)
    mark("deployed_stopped")
    try:
        start_unit("tts", "tarsos.tts", {})
        start_unit("core", "tarsos.core", {
            "TARS_LLM_PROVIDER": "openai-compatible",
            "TARS_STATE_FILE": str(RUN / "state.json"),
            "TARS_GENERATION_FILE": str(RUN / "boot-generation"),
        })
        start_unit("audio", "tarsos.audio", {
            "TARS_STT_MODEL_DIR": str(HOME / "TARS-OS/models/sherpa-onnx-whisper-base.en"),
            "TARS_SPK_MODEL_DIR": str(HOME / "TARS-OS/models/campplus-en"),
        })
        stop_evt = asyncio.Event()
        samp = asyncio.ensure_future(sampler(stop_evt))
        # readiness: sockets + IDLE state published
        deadline = time.monotonic() + 180
        while time.monotonic() < deadline:
            if (RUN / "bus.sock").exists() and (RUN / "tts.sock").exists():
                try:
                    st = json.loads((RUN / "state.json").read_text())
                    if st.get("state") == "IDLE":
                        break
                except Exception:
                    pass
            await asyncio.sleep(0.25)
        else:
            raise RuntimeError("test stack not ready in 180 s")
        await asyncio.sleep(2)
        notify_info = {k: unit_show(u) for k, u in UNITS.items()}
        mark("ready", units=notify_info)
        boot = json.loads((RUN / "state.json").read_text())["boot_generation"]
        observer = BusClient(RUN / "bus.sock", require_seqpacket=True)
        client = BusClient(RUN / "bus.sock", require_seqpacket=True)
        await observer.__aenter__()
        await client.__aenter__()
        obs = Obs()

        async def observe():
            while True:
                eff = await observer.recv_effect()
                if eff is None:
                    return
                e = {"t": rel(), "type": type(eff).__name__,
                     "turn_id": getattr(eff, "turn_id", None)}
                if isinstance(eff, PublishState):
                    e["state"] = eff.state.value
                # AnchorSet/GateResult are Events, not effects: they
                # never arrive here (decode_effect rejects them).
                # Verdict proof comes from audio.log (parsed into
                # result.json at the end; round-2 Fix 4).
                obs.effects.append(e)
                with open(effects_path, "a") as fh:
                    fh.write(json.dumps(e) + "\n")

        obs_task = asyncio.ensure_future(observe())

        async def drain_send_client():
            # The send client must also READ: core broadcasts every
            # effect to every client, and an unread client socket
            # fills until core drops it (observed live: 5 s write
            # timeout -> dead client -> BrokenPipe on next Tap).
            while True:
                eff = await client.recv_effect()
                if eff is None:
                    return

        drain_task = asyncio.ensure_future(drain_send_client())

        def play(clip):
            proc = subprocess.Popen(
                ["pw-play", "--target", RAW_SINK, str(clip)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return proc

        async def run_turn(kind):
            """One clip-turn. kind=tap plays after LISTENING publish;
            kind=followup plays 0.4 s after FOLLOW_UP. Returns record."""
            rec = {"kind": kind}
            turn_seg = len(obs.effects)
            if kind == "tap":
                await client.send(Tap())
                lst = await obs.wait_any({"LISTENING"}, timeout=45)
            else:
                await asyncio.sleep(0.4)
                lst = None  # already in FOLLOW_UP; LISTENING comes from speech
            clip = next(clip_iter)
            rec["clip"] = clip.name
            t_play = time.monotonic()
            rec["t_play"] = round(t_play - T0, 3)
            proc = play(clip)
            rec["pwplay_pid"] = proc.pid
            if kind == "followup":
                lst = await obs.wait_any({"LISTENING", "IDLE"}, timeout=30)
                if lst.get("state") == "IDLE":
                    rec["outcome"] = "window_expired_before_speech"
                    rec["t_end"] = lst["t"]
                    turns.append(rec)
                    return rec
            rec["turn_id"] = lst["turn_id"]
            rec["t_listening"] = lst["t"]
            gat = await obs.wait_any({"GATING"}, timeout=60)
            rec["t_gating"] = gat["t"]
            nxt = await obs.wait_any({"THINKING", "IDLE"}, timeout=30)
            if nxt.get("state") == "IDLE":
                rec["outcome"] = "rejected_at_gate"
                rec["t_end"] = nxt["t"]
                turns.append(rec)
                return rec
            rec["t_thinking"] = nxt["t"]
            # Round-1 Fix 3(c): a >4 s clip cannot decode in one
            # pass (TRANSCRIBE_MS=4000) -- GATING->LISTENING resume
            # cycles made the first-GATING span meaningless. Report
            # the LAST GATING entry before THINKING as the span.
            seg_effs = obs.effects[turn_seg:]
            gatings = [e["t"] for e in seg_effs
                       if e.get("type") == "PublishState"
                       and e.get("state") == "GATING"
                       and e["t"] <= nxt["t"]]
            rec["t_gating_first"] = gatings[0] if gatings else rec.get("t_gating")
            rec["t_gating_last"] = gatings[-1] if gatings else rec.get("t_gating")
            if rec["t_gating_last"] is not None:
                rec["gating_span_last_ms"] = round(
                    (rec["t_thinking"] - rec["t_gating_last"]) * 1000)
            rec["gating_entries"] = len(gatings)
            spk = await obs.wait_any({"SPEAKING"}, timeout=45)
            rec["t_speaking"] = spk["t"]
            end = await obs.wait_any({"FOLLOW_UP", "IDLE"}, timeout=120)
            rec["t_end"] = end["t"]
            rec["outcome"] = ("follow_up" if end.get("state") == "FOLLOW_UP"
                              else "idle_direct")
            turns.append(rec)
            mark(f"turn{len(turns)}", **{k: rec[k] for k in
                 ("kind", "clip", "outcome") if k in rec})
            return rec

        first = await run_turn("tap")
        n_soak = 1
        while n_soak < 10:
            last = turns[-1]
            if last["outcome"] == "follow_up":
                # already in FOLLOW_UP: play next clip into the window
                await run_turn("followup")
            elif last["outcome"] in ("rejected_at_gate", "idle_direct",
                                     "window_expired_before_speech"):
                await run_turn("tap")
            else:  # window expired while idle between turns
                await run_turn("tap")
            n_soak = len(turns)
        mark("soak10_done", turns=len(turns))
        # FSM back to IDLE (window expiry) before locked test
        if turns[-1]["outcome"] == "follow_up":
            await obs.wait_any({"IDLE"}, timeout=30)
        mark("idle_after_soak", state=json.loads(
            (RUN / "state.json").read_text()).get("state"))
        # --- conversation lock: ModeSet LOCKED via bus -------------------
        seg = len(obs.effects)
        await client.send(ModeSet(mode=Mode.LOCKED))
        await asyncio.sleep(0.3)
        seg = len(obs.effects)
        locked_rec = await run_turn("tap")
        states = obs.states_since(seg)
        mark("locked_turn", outcome=locked_rec["outcome"],
             states=states, no_follow_up=("FOLLOW_UP" not in states))
        await client.send(ModeSet(mode=Mode.NORMAL))
        await asyncio.sleep(0.3)
        # --- thermal extension: tap turns until target load duration -----
        while time.monotonic() - T0 < THERMAL_TARGET_S:
            await run_turn("tap")
            if turns[-1]["outcome"] == "follow_up":
                await obs.wait_any({"IDLE"}, timeout=30)
        mark("thermal_done", turns=len(turns))
        notify_final = {k: unit_show(u) for k, u in UNITS.items()}
        mark("units_final", units=notify_final)
        obs_task.cancel()
        await asyncio.gather(obs_task, return_exceptions=True)
        await client.close()
        await observer.close()
        stop_evt.set()
        await asyncio.gather(samp, return_exceptions=True)
    finally:
        stop_units()
        restart_deployed()
        # Round-1 Fix 3(a): primary logs are the StandardOutput/Error
        # files under RUN; this _UID journal dump is only a fallback
        # for images without a user journal (the old --user dump was
        # empty on this image).
        for key, unit in UNITS.items():
            try:
                out = sh("journalctl", f"_UID={os.getuid()}", "-u", unit,
                         "--no-pager", "-n", "300", timeout=30).stdout
                (RUN / f"{key}-journal.txt").write_text(out)
            except Exception as exc:
                print(f"journal {unit} failed: {exc!r}", flush=True)
    result = {"marks": marks, "turns": turns,
              "audio_log_verdicts": parse_audio_log(RUN / "audio.log"),
              "thermal_samples": len(thermal),
              "thermal_target_s": THERMAL_TARGET_S,
              "final_state": json.loads((RUN / "state.json").read_text())
              if (RUN / "state.json").exists() else {}}
    (RUN / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    asyncio.run(main())
