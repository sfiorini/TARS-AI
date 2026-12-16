import hashlib,json,wave
from pathlib import Path
from importlib.metadata import version
import numpy as np
from tarsos import tts
assert '/TARS-OS/' in tts.__file__ and version("piper-tts")=='1.9.1'
print('engine',tts.__file__,version('piper-tts'))
prompt = 'I can check the weather while you finish your coffee.'
assert tts.segment_clauses(prompt)==[prompt]
print(prompt)
for name,spk in tts.TTS_VOICES['tars'].speaker_id_map.items():
    engine = tts.PiperEngine(voice_name='tars',speaker=spk)
    x=engine.synthesize_clause(prompt)
    assert engine.speaker_id==spk and engine.sample_rate_hz==22050 and engine.voice_name=='tars'
    audio=tts.floats_to_pcm16(x)
    p=Path(f'src22/sp{spk}.wav')
    assert not p.exists()
    with wave.open(str(p),'wb') as wf:
        wf.setparams((1,2,22050,0,'NONE','none'))
        wf.writeframes(audio)
    print(spk,name,round(len(x)/22050,3),max(abs(x)),hashlib.sha256(audio).hexdigest()[:12],flush=True)
    del engine
Path('sentence.txt').write_text(prompt+'\n')
