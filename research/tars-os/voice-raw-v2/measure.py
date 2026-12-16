"""Dry measurements from the saved Pi kit. No speaker output.
F0 = rough median voiced autocorrelation estimate. Band = percent
of 80 Hz-10 kHz Welch power in 4.8-10 kHz, not a perceptual score.
"""
from render import *
from scipy.signal import resample_poly, welch, find_peaks
from math import gcd
def pitch(x,rate):
    factor=gcd(rate,8000)
    x=resample_poly(x,8000//factor,rate//factor)
    f0=[]
    for i in range(0,len(x)-400,80):
        w=x[i:i+400]
        w=w-np.mean(w)
        if np.mean(w**2)<1e-4:
            continue
        a=np.correlate(w,w,'full')[399:399+125]
        energy=np.r_[0,np.cumsum(w*w)]
        d=np.arange(len(a))
        cc=a/np.sqrt(energy[len(w)-d]*(energy[-1]-energy[d]))
        tops=find_peaks(cc)[0]
        tops=tops[(tops>=31)&(tops<=123)]
        if len(tops)==0: continue
        candidates=tops[cc[tops]>=max(.60,.90*max(cc[tops]))]
        if len(candidates)==0: continue
        k=candidates[0]
        lag=k+0.5*(cc[k-1]-cc[k+1])/(cc[k-1]-2*cc[k]+cc[k+1])
        f0.append(8000/lag)
    return round(float(np.median(f0)),1),len(f0)
def stats(path):
    with wave.open(str(path),'rb') as f:
        assert f.getsampwidth()==2 and f.getnchannels()==1
        rate=f.getframerate()
        pcm=f.readframes(f.getnframes())
    x=np.frombuffer(pcm,dtype='<i2').astype(float)/32768
    l,tp=loud(pcm,rate)
    f0,n=pitch(x,rate)
    freq,p=welch(x,rate,nperseg=2048)
    keep=(freq>=80)&(freq<=10000)
    frac=sum(p[keep&(freq>=4800)])/sum(p[keep])
    centroid=sum(p[keep]*freq[keep])/sum(p[keep])
    return dict(seconds=round(len(x)/rate,4),f0_Hz=f0,frames=n,LUFS=l,dBTP=tp,peak_dBFS=round(float(20*np.log10(np.max(np.abs(x)))),3),rms_dBFS=round(float(10*np.log10(np.mean(x*x))),2),band_percent=round(float(100*frac),3),centroid_Hz=round(float(centroid),1))
if __name__=='__main__':
    rows={}
    for p in sorted(Path('src22').glob('*.wav'))+sorted(Path('kit').glob('*.wav')):
        row=stats(p)
        rows[p.stem]=row
        print(f'{p.stem:25}', *row.values(),flush=True)
    print('RAW kit median LUFS',np.median([r['LUFS'] for k,r in rows.items() if k.startswith('raw_')]),'max TP',max(r['dBTP'] for k,r in rows.items() if k.startswith('raw_')))
    Path('kitstats.json').write_text(json.dumps(rows,indent=2))
