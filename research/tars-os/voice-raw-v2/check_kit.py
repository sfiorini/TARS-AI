from pathlib import Path
import os,shutil,subprocess,sys,json,wave
import numpy as np
from ceiling import loud
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('kit').resolve()
stub=Path('testbin').resolve()
os.environ['PATH']=str(stub)+os.pathsep+os.environ['PATH']
assert Path(shutil.which('pw-play')).resolve()==stub/'pw-play'
files=sorted(root.glob('*.wav'))
assert len(files)==17 and len(list(root.iterdir()))==19
def helper(*args):
    return subprocess.run([root/'play.sh',*args],cwd='/tmp',capture_output=True,timeout=15)
louds=[]
for p in files:
    with wave.open(str(p)) as w:
        assert w.getparams()[:3]==(1,2,48000)
        audio=w.readframes(w.getnframes())
        assert 2<w.getnframes()/48000<3
    run=helper(p.name)
    assert run.returncode==0 and len(run.stdout)==len(audio), (p.name,run.returncode,run.stderr)
    l,tp=loud(run.stdout)
    louds.append(l)
    assert abs(l+24)<0.1 and tp<0,(p.name,l,tp)
    run=helper('--fixed',p.name)
    assert run.returncode==0 and len(run.stdout)==len(audio)
    error=np.max(np.abs(np.frombuffer(audio,dtype='<i2').astype(float)*10**(-6/20)-np.frombuffer(run.stdout,dtype='<i2')))
    assert error<2,(p.name,error)
for args in [(),('../demo_tars.wav',),('--fixed',),('raw_sp8.wav',),('file.wav','file.wav')]:
    run=helper(*args)
    assert run.returncode==2 and not run.stdout
print(len(files),'WAVs verified, no audio sent. Matched LUFS range',min(louds),max(louds),'fixed gain verified, invalid input refused')
