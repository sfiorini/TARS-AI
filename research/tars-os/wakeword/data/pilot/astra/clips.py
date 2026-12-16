"""Shared file handling and acoustic cuts. No dependency on pilot.py."""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
here=Path(__file__).resolve().parent
data=here.parents[1]
sr=16000
def files(pattern):return sorted(data.glob(pattern))
def read(f):
    x,r=sf.read(f,dtype='float32')
    if x.ndim>1:x=x.mean(1)
    return resample_poly(x,16000,r).astype('f') if r!=16000 else x
def rms(x,axis=None):return np.sqrt(np.mean(x.astype(float)**2,axis=axis)+1e-15)
def db(x,axis=None):return 20*np.log10(rms(x,axis))
def env(x,n=160):return db(x[:len(x)//n*n].reshape(-1,n),1)
def bounds(x,after=1.7):
    # In these recordings the acoustic prompt ends by 1.61 s.
    v=env(x)
    active=np.flatnonzero((np.arange(len(v))>=round(after*100))&(v>-40))
    a,c=active[0],active[-1]+1
    lo,hi=a+int(.30*(c-a)),a+int(.65*(c-a))
    b=lo+v[lo:hi].argmin()
    return a*160,b*160,c*160
def parts(x):
    a,b,c=bounds(x)
    return x[a-800:b],x[b:c+2560]
def wide(x):return x[26400:53600]
real=[read(f) for f in files('pos_real/*wav')]
speech=[read(f) for f in files('neg_speech/*wav')]
room=read(data/'neg_noise/p3_noise_full.wav')
