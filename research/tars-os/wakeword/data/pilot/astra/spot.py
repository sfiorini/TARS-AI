"""Offline prototype for a 3 s owner-only listening window, not an always-on release.
Run .venv/bin/python data/pilot/astra/spot.py path/to/file.wav [...]. Needs spot.npz, NumPy, SciPy, soundfile.
Frame end times are relative to the input; no prompt position, reset padding or endpoint labels are used.
"""
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.fft import rfft
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
from scipy.signal import resample_poly
import soundfile as sf

class OwnerSpotter:
    def __init__(self,model=Path(__file__).with_suffix('.npz')):
        with np.load(model) as m:
            self.mel=m['mel']
            self.w=m['W']
            self.threshold=float(m['threshold'])
            self.cutoff=float(m['cutoff'])
            self.window=np.hanning(480).astype('f')
            self.kernels={}
            for length in m['durations']:
                t=interp1d(np.linspace(0,1,len(m['ref'])),m['ref'],axis=0)(np.linspace(0,1,length)).astype('f')
                t-=t.mean(0)
                self.kernels[length]=(t/np.linalg.norm(t)).ravel()
    def candidates(self,x):
        """Return one minimum of the two word logits for each 10 ms step, for proposals above cutoff."""
        if len(x)<480:return np.empty(0)
        fr=sliding_window_view(np.asarray(x,dtype='f'),480)[::160]
        pw=abs(rfft(fr*self.window,512))**2
        z=10*np.log10(pw@self.mel.T/(self.window.sum()**2)+1e-10)
        z-=.85*z.mean(1,keepdims=True)
        power=np.mean(fr**2,1,dtype=float)
        y=np.full(len(z),-np.inf)
        cs=np.r_[0.,power.cumsum()]
        sm=np.vstack([np.zeros(z.shape[1]),z.cumsum(0,dtype=float)])
        sq=np.r_[0.,(z.astype(float)**2).sum(1).cumsum()]
        for length,kernel in self.kernels.items():
            starts=np.flatnonzero(cs[length:]-cs[:-length] > length*1e-5)
            if starts.size==0:continue
            views=sliding_window_view(z,length,axis=0).transpose(0,2,1)
            for i in range(0,len(starts),512):
                ix=starts[i:i+512]
                end=ix+length
                norm=np.sqrt(np.maximum(1e-10,sq[end]-sq[ix]-((sm[end]-sm[ix])**2).sum(1)/length))
                sim=(views[ix].reshape(len(ix),-1)@kernel)/norm
                matched=ix[sim>=self.cutoff]
                if not len(matched):continue
                v=views[matched]
                v=gaussian_filter1d(np.maximum(v,v.max(-1,keepdims=True)-44.),.8,axis=-1)
                v-=v.mean(-1,keepdims=True)
                v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),3.)
                logits=[]
                for (a,b),w in zip(((.0,.36),(.38,.96)),self.w):
                    sub=v[:,round(a*length):round(b*length)]
                    desc=np.concatenate([f.mean(1) for f in np.array_split(sub,4,axis=1)],axis=1)
                    logits.append(desc@w[:-1]+w[-1])
                np.maximum.at(y,matched+length-1,np.minimum(*logits))
        return y
    def events(self,x,block=160000):
        """Process in overlapping blocks. Each decision uses only samples through the reported endpoint."""
        last=-10000
        hits=[]
        assert block%160==0 and block>=160
        for i in range(0,len(x),block):
            start=max(0,i-16000)
            scores=self.candidates(x[start:i+block])
            on=scores>=self.threshold
            for j in np.flatnonzero(on[1:]&on[:-1]):
                end=start+(j+4)*160
                if end>i and end-last>=16000:
                    hits.append(float(end)/16000.)
                    last=end
        return hits
def decode(path):
    x,rate=sf.read(path,dtype='float32')
    if x.ndim==2:x=x.mean(1)
    return x if rate==16000 else resample_poly(x,16000,rate)
if __name__=='__main__':
    import sys
    detector=OwnerSpotter()
    for filename in sys.argv[1:]:
        print(filename,detector.events(decode(filename)))
