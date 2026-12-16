"""Trace the pilot's fixed seeds without writing features or modifying the pilot."""
from clips import *
import sys,random
sys.path.insert(0,str(data.parent))
import pilot
class Trace(random.Random):
    def __init__(self):
        super().__init__(11);self.mixed=0;self.start=None
    def uniform(self,a,b):
        if (a,b)==(15,25):self.mixed+=1
        return super().uniform(a,b)
    def randrange(self,*args):
        n=super().randrange(*args)
        self.start=n
        return n
rng=Trace()
tr,tg,ng=pilot.sources()
for mode in ('matched','orig'):
    for kind,fs,reps in [('real',tr,6),('synth',tg,6)]+[(k,v,4) for k,v in ng.items()]:
        prev=rng.mixed
        count=padded=0
        early=[]
        for f in fs:
            y=pilot.load16(f)
            x=pilot.trim(y)
            if len(x)<(2000 if reps==6 else 1000):continue
            for _ in range(reps):
                rng.start=None
                window=pilot.window(x,rng,matched=mode=='matched',noise=room)
                count+=1
                padded+=int(len(x)<32000)
                if kind=='speech':
                    start=np.flatnonzero(np.convolve(abs(y),np.ones(320)/320,'same')>.01)[0]-1600 + rng.start
                    early.append(int(start<26400))
        print(mode,kind,count,'mixed',rng.mixed-prev,'padded',padded,'owner sentence windows begin before 1.65s',sum(early) if early else '-')
    starts=np.asarray([rng.randrange(0,len(room)-pilot.WIN) for _ in range(150)])
    print(mode,'noise clips min offset s',min(starts)/sr,'touch event',sum(starts<2.2*sr))
