"""Run with .venv/bin/python data/pilot/astra/replay.py from tools/wakeword."""
import numpy as np, soundfile as sf, json
from pathlib import Path
from scipy.signal import resample_poly
from openwakeword.model import Model
here=Path(__file__).resolve().parent
d=here.parents[1]
p=here.parent
def files(pattern): return sorted(d.glob(pattern))
def load(f):
    x,r=sf.read(str(f),dtype='float32')
    return resample_poly(x,16000,r).astype('f') if r!=16000 else x
models=files('pilot/feat/hey_tars_*.onnx')+[d/'hey_tars_v0.1.onnx']
np.random.seed(78)
m=Model(wakeword_models=list(map(str,models)),inference_framework='onnx')
keys=list(m.models)
j=keys.index('hey_tars_matched_acav')
print(keys,flush=True)
sr=16000
b=1280
noise=load(d/'neg_noise/p3_noise_full.wav')
quiet=noise[60*sr:80*sr]
def raw(x,reset=False,legacy=False):
    if reset:m.reset()
    return np.array([[s[k] for k in keys] for s in (m.predict(q) for q in (np.clip(x[:((len(x)-int(legacy))//b)*b],-1,1)*32767).astype(np.int16).reshape(-1,b))])
def runs(x,thr=.5):
    ons=np.r_[0,x>=thr,0].astype(int)
    return [(round((a+1)*.08,3),round(c*.08,3),c-a) for a,c in zip(np.flatnonzero(np.diff(ons)==1),np.flatnonzero(np.diff(ons)==-1))]
def warmed(x,mode='r'):
    pre,post=40*b,28*b+(-len(x))%b
    bg=quiet if mode=='r' else np.zeros_like(quiet)
    return raw(np.r_[bg[:pre],x,bg[pre:pre+post]])[40:]
def do_eval():
    s=raw(noise,True)
    print('room',s.shape,'max',s.max(0),'peak frame ends',np.round((1+s.argmax(0))*.08,3),'from 5 onward max',s[63:].max(0),'contig runs', [runs(z) for z in s.T])
    print('room matched acav score trace',[(round((i+1)*.08,2),round(float(q),5)) for i,q in enumerate(s[:55,j]) if q>.04])
    np.save(here/'room_scores.npy',s)
    rr=files('pos_real/*wav')
    for f in rr[24:]:
        x=load(f)
        print(f.name,'orig legacy / swapped 2.05 2.6 2.9 3.2 / all noise',[(round(float(t.max()),6),round(float(26+t.argmax())*.08,3)) for t in [raw(np.r_[noise[:n],x[n:]],True,True)[25:,j] for n in (0,32800,41600,46400,51200,len(x))]])
    vanished=noise[:5*sr].copy()
    vanished[22400:40000]=quiet[:17600]
    trans=quiet[:10*sr].copy()
    trans[102400:120000]=noise[22400:40000]
    for k,test in [('cold 5s',noise[:80000]),('cold zeros',np.zeros(80000)),('cold quiet',quiet[:80000]),('cold excised',vanished),('cold transplanted+5s',trans),('warm 5s',noise[:80000]),('warm excised',vanished),('warm transplanted+5s',trans),('warm zeros',np.zeros(80000)),('warm quiet',quiet[:80000]),('warm only event',noise[22400:40000])]:
        t=raw(test,True) if k.startswith('cold') else warmed(test)
        print(k,'first5',round(float(t[:25,j].max()),6),'all peak',round(float(t[:,j].max()),6),'after2',round(float(t[25:,j].max()),6),'t',round(float(t[:,j].argmax()+1)*.08,3),runs(t[:,j]))
    groups={'real':rr[24:], 'piper':files('pilot/pos_exact/*wav')[500:], 'conf':files('pilot/confusers/*wav'), 'ordinary':files('pilot/neg_tars/*wav')[15:], 'owner_other':files('neg_speech/*wav'), 'libri':files('neg_libri/*flac')[200:320], 'libri_more':files('neg_libri/*flac')[320:]}
    allscores={}
    def report(k,sc):
        a=np.stack([v.max(0) for v in sc])
        t=np.stack([np.minimum(v[1:],v[:-1]).max(0) for v in sc])
        print(k,len(sc),'fire',(a>=.5).sum(0),'2cons',(t>=.5).sum(0),'matched acav min mean max',np.array([a[:,j].min(),a[:,j].mean(),a[:,j].max()]).round(5),'max2',round(float(t[:,j].max()),6),flush=True)
    for k,fs in groups.items():
        sc=[warmed(load(f)) for f in fs]
        report(k,sc)
        for f,v in zip(fs,sc):allscores[k+'/'+f.stem]=v
        if k=='conf':
            mani=json.loads((p/'confuser_manifest.json').read_text())
            for i in range(0,39,3):
                print(mani[i]['phrase'],'matched-acav',[round(float(z[:,j].max()),3) for z in sc[i:i+3]])
        if k=='real': print('real matched-acav',[round(float(z[:,j].max()),4) for z in sc])
        if k in ['conf','piper']:
            report(k+' zero padding',[warmed(load(f),'0') for f in fs])
    np.savez(here/'padded.npz',keys=keys,**allscores)
    for k in ['real','piper','conf','ordinary','owner_other','libri']:
        ts=[raw(load(f),True,True)[25:] for f in groups[k]]
        a=np.array([z.max(0,initial=0) for z in ts])
        print('legacy',k,len(ts),'no frames',sum(len(z)==0 for z in ts),'fire',(a>=.5).sum(0),'mean',a.mean(0).round(4),'max',a.max(0).round(4),flush=True)
if __name__=='__main__':do_eval()
