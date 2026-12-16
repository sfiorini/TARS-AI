from replay import *
from pathlib import Path
from clips import real
for f in (Path('/tmp/probe_tars_0.92.wav'),Path('/tmp/probe_tars_1.0.wav')):
    if f.exists():
        x=load(f)
        print(f.name,round(len(x)/sr,4),'seconds. retained legacy scores',len(raw(x,True,True)[25:]),'corrected peak',round(warmed(x)[:,j].max(),6))
for cut in (2.6,2.9,3.2):
    a=round(cut*sr)
    for name,src in [('zero',np.zeros(a)),('quiet',quiet[:a]),('original',noise[:a])]:
        print(cut,name,'legacy window; peaks',np.round([raw(np.r_[src,x[a:]],True,True)[25:,j].max() for x in real[24:]],6))
for offset in (0,1280,50*1280,64*1280,120*1280):
    x=np.r_[quiet[:offset],noise[:5*sr]]
    s=raw(x,True)[offset//1280:,j]
    print('prefix',round(offset/sr,3),'peak and at +2.08',s.max(),s[25])
