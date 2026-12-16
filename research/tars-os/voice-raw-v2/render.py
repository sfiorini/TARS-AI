"""Run from this directory with ~/tars-os-test/.venv/bin/python -B render.py.
Reuses 22.05 kHz PCM frozen by synth.py. Does not touch any service or sink.
"""
from pathlib import Path
import json, subprocess, wave
from dataclasses import replace
import numpy as np
from tarsos import tts
from overshoot import read
from ceiling import loud

root=Path.home()/'tars-os-test'
assert Path(tts.__file__).is_relative_to(root)
configs={key:tts.load_dsp_config(root/'models'/name) for key,name in tts.DSP_PROFILES.items()}
text=Path('sentence.txt').read_text().strip()
class Recorded:
    sample_rate_hz=22050
    def __init__(self,pcm):
        self.x=np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32767
        assert tts.floats_to_pcm16(self.x)==pcm
    def synthesize_clause(self,clause):
        assert clause==text
        return self.x
    def warm(self):
        pass
def through_pipe(pcm,cfg):
    dsp=tts.FfmpegDspChain(cfg)
    stream=tts.PiperTtsStream(Recorded(pcm),dsp)
    try:
        return b''.join(stream.synthesize(text))
    finally:
        stream.close()
        dsp.close()
def output(src,name,cfg):
    out=Path('kit')/f'{name}.wav'
    tts._write_wav(out,through_pipe(read(src),cfg))
    print(name,tts.build_filtergraph(cfg),flush=True)
def oracle(src,name,cents):
    out=Path('kit')/f'{name}.wav'
    sox=Path(f'{name}_22.wav')
    subprocess.run(['sox','-R',str(src),str(sox),'pitch',str(cents),'flanger','5','3','0','70','0.4','triangle','25','quad','gain','-n','-3'],check=True,timeout=10)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(sox),'-af','aresample=48000','-ac','1','-c:a','pcm_s16le',str(out)],check=True,timeout=10)
    print(name,'SoX',cents,flush=True)
if __name__=='__main__':
    Path('kit').mkdir(exist_ok=True)
    for i in range(8):
        src=Path('src22')/f'sp{i}.wav'
        output(src,f'raw_sp{i}',configs['raw'])
        if i in (0,5):
            for which in ('natural','tars'):
                output(src,f'{which}_sp{i}',configs[which])
        if i==0:
            c=configs['classic']
            output(src,'classic_sp0',c)
            output(src,'classic_no_flanger_sp0',replace(c,flanger_enabled=False))
            output(src,'classic_no_pitch_sp0',replace(c,pitch=1.0))
            oracle(src,'sox_raw_sp0',-50)
            oracle(src,'sox_c2_sp0',-150)
    print('rendered',len(list(Path('kit').glob('*.wav'))))
