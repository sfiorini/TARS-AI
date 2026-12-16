import json
from pathlib import Path
kit=Path('kit')
stats=json.loads(Path('kitstats.json').read_text())
specs={
    **{f'raw_sp{i}':f'Raw Piper, {s}' for i,s in enumerate(('anger','curiosity','fear','joy','love','neutral','sadness','surprise'))},
    'natural_sp0':'Natural, same speaker 0 take',
    'natural_sp5':'Natural, same speaker 5 take',
    'classic_sp0':'Deployed classic recipe, Rubber Band −50 cents and flanger',
    'classic_no_flanger_sp0':'Classic with only the flanger disabled',
    'classic_no_pitch_sp0':'Classic with only the pitch shift disabled',
    'sox_raw_sp0':'Real SoX on dry speaker 0, December recipe at −50 cents with flanger',
    'sox_c2_sp0':'Real SoX on dry speaker 0, November C2 recipe at −150 cents with flanger',
    'tars_sp0':'v5 character processing on speaker 0',
    'tars_sp5':'v5 character processing with the TARS-OS default speaker 5',
}
assert set(specs)=={p.stem for p in kit.glob('*.wav')}
assert all(stats[k]['LUFS']>-24 for k in specs)
play="""#!/bin/bash
# One clip only. No default ALSA output, persistent level or service changes.
set -euo pipefail
cd -- "$(dirname -- "$0")"
fixed=0
if [[ ${1:-} == --fixed ]]; then fixed=1; shift; fi
if [[ $# != 1 ]]; then
    echo 'Usage: ./play.sh [--fixed] name.wav' >&2
    exit 2
fi
case "$1" in
"""
for name in specs:
    play+=f"    {name}.wav) gain={-24-stats[name]['LUFS']:.2f} ;;\n"
play+="""
    *) echo 'Choose a filename from README.md.' >&2; exit 2 ;;
esac
if [[ ! -f "$1" ]]; then echo "Missing clip: $1" >&2; exit 1; fi
if (( fixed )); then gain=-6; fi
printf '%s  (%s dB) -> echo_cancel_sink\\n' "$1" "$gain" >&2
timeout -k 1 10 ffmpeg -nostdin -v error -i "$1" -af "volume=${gain}dB" -ar 48000 -ac 1 -f s16le - |
    timeout -k 1 12 pw-play --target echo_cancel_sink --rate 48000 --channels 1 --format s16 -a -
"""
script=kit/'play.sh'
script.write_text(play)
script.chmod(0o755)
readme="""# TARS voice audition

Every file says “I can check the weather while you finish your coffee.”
The Pi rendered it once per speaker with the deployed TARS.onnx and Piper 1.9.1.
Each version of a speaker uses the exact same 22.05 kHz source samples.
The WAVs are 48 kHz mono signed 16-bit PCM at their original profile levels.

## Listen on the robot

Run one clip at a time from this directory when you are ready. Start with
the first three below to compare processing while holding the speaker fixed.
Then compare raw speakers 0 and 5 and the other six raw voices.

```sh
cd ~/voice-demos/v2
./play.sh classic_sp0.wav
./play.sh raw_sp0.wav
./play.sh sox_c2_sp0.wav
./play.sh raw_sp5.wav
```

The robot's echo-cancel sink and USB output were both at 100% when checked.
The helper only turns files down. It uses FFmpeg for a fixed gain per file
to match them near −24 LUFS, then sends mono 48 kHz s16 to
`pw-play --target echo_cancel_sink` like the TTS worker. It leaves system
volume, services, settings and WAV files alone. To compare the profiles'
relative levels, use `./play.sh --fixed raw_sp0.wav` and the same option for
each comparison. This subtracts 6 dB from every file. Start at a comfortable
speaker volume. Direct WAV playback can be considerably louder.

## What to compare

- For the metallic sound, compare classic with its two one-effect omissions.
  The other settings, including the ceiling, stay fixed.
- Compare classic with sox_raw at the same −50 cents. Both use a flanger.
  SoX normalizes the whole file. Classic uses a streaming ceiling.
- The November 9 audition notes describe C2 at −150 cents on TARS.onnx.
  The later −50 recipe was tuned on another voice. Both SoX renders here
  use speaker 0, the library default. These are reconstructions.
- Raw preserves Piper's tone, with only resampling and a 0.98 output peak
  guard. Natural adds cutoff filters, makeup gain and a lower ceiling.
  The v5 tars profile includes the 32 Hz ring effect.
- Choose a speaker and processing profile separately. Only raw, natural,
  classic and tars are selectable profiles. The two omissions and the two
  SoX renders are comparisons.

## Files and measured digital levels

LUFS and dBTP are FFmpeg loudnorm input readings on the original WAV files,
before the playback helper's attenuation. These are digital file measurements.

| File | Voice or reference | Seconds | LUFS | dBTP |
| --- | --- | ---: | ---: | ---: |
"""
for name,desc in specs.items():
    r=stats[name]
    readme+=f"| `{name}.wav` | {desc} | {r['seconds']:.3f} | {r['LUFS']:.2f} | {r['dBTP']:.2f} |\n"
(kit/'README.md').write_text(readme)
