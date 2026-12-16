import json,wave,subprocess as sp
from pathlib import Path
import numpy as np
def read(p):
    with wave.open(str(p)) as f:
        assert f.getframerate()==22050 and f.getsampwidth()==2 and f.getnchannels()==1
        return f.readframes(f.getnframes())
def ff(pcm,graph,fmt):
    proc=sp.run(['ffmpeg','-v','error','-f','s16le','-ar','22050','-ac','1','-i','pipe:0','-af',graph,'-ar','48000','-ac','1','-f',fmt,'pipe:1'],input=pcm,stdout=sp.PIPE,check=True,timeout=10)
    return np.frombuffer(proc.stdout, {'s16le':'<i2','f64le':'<f8'}[fmt])
if __name__=='__main__':
    groups={'kits':sorted(Path('src22').glob('*.wav')),'p3c':sorted(Path('../p3c/out').glob('sp[05]_*_raw_*.wav'))}
    assert [len(x) for x in groups.values()]==[8,72]
    output={}
    for g,clips in groups.items():
        data=[]
        for p in clips:
            pcm=read(p)
            y=ff(pcm,'aresample=48000','f64le')
            z=ff(pcm,'aresample=48000','s16le')
            row=dict(file=p.name,seconds=round(len(y)/48000,4),peak64=float(np.max(np.abs(y))),over=int(np.sum(np.abs(y)>1)),rail16=int(np.sum((z>=32767)|(z<=-32768))),total=len(y))
            data.append(row)
            if g=='kits':print(row,flush=True)
        print(g,'n',len(data),'overs',sum(r['over'] for r in data),'in',sum(r['over']>0 for r in data),'clips, rail16',sum(r['rail16'] for r in data),'in',sum(r['rail16']>0 for r in data),'clips, max',max(r['peak64'] for r in data), 'sample count',sum(r['total'] for r in data),flush=True)
        output[g]=data
    Path('overshoot.json').write_text(json.dumps(output,indent=2))
