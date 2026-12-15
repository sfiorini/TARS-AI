#!/bin/bash
# M2 P6 soak wrapper (Pi): deployed live units are stopped while the
# test stack (transient Type=notify units from ~/tars-os-test) owns
# the mic/sink, and ALWAYS restarted on exit (trap). The harness
# itself also restarts them in its finally; this trap covers a
# hard kill of the harness/ssh.
cleanup() {
  systemctl --user start tars-core tars-audio tars-tts || true
}
trap cleanup EXIT
systemctl --user stop tars-core tars-audio tars-tts || true
mkdir -p ~/tars-p6-run
timeout 1000 ~/TARS-OS/.venv/bin/python ~/tars-spike/p6_soak.py \
  > ~/tars-p6-run/soak-stdout.log 2>&1
echo "HARNESS_RC=$?"
tail -n 120 ~/tars-p6-run/soak-stdout.log
systemctl --user show tars-core tars-audio tars-tts \
  -p Id,ActiveState,SubState,NRestarts --no-pager
