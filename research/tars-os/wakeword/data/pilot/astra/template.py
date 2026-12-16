"""Owner-only enrollment experiment. Run from tools/wakeword using .venv/bin/python data/pilot/astra/template.py.
Scores all candidate endpoints, no VAD segmentation or knowledge of prompt position during inference.
"""
from clips import *
from scipy.fft import rfft
from numpy.lib.stride_tricks import sliding_window_view
from scipy.interpolate import interp1d
import json
# 32 log-Mel channels at 10ms resolution
cut=700*((1+np.array([90.,7100.])/700)[0]*((1+7100/700)/(1+90/700))**np.linspace(0,1,34)-1)
spectral=np.fft.rfftfreq(512,1./sr)
mel=np.stack([np.maximum(0,np.minimum((spectral-l)/(c-l),(h-spectral)/(h-c))) for l,c,h in zip(cut,cut[1:],cut[2:])])
mel=(mel/mel.sum(1,keepdims=True)).astype('f')
win=np.hanning(480).astype('f')
durations=list(range(48,89,4))
def features(x):
    fr=sliding_window_view(x.astype('f'),len(win))[::160]
    pw=abs(rfft(fr*win,512))**2
    vals=10*np.log10(pw@mel.T/(win.sum()**2)+1e-10)
    return vals-.85*vals.mean(1,keepdims=True),np.mean(fr**2,1,dtype=float)
def normalize(z):
    y=z-z.mean(0)
    return y/np.linalg.norm(y)
def warp(z,L):
    return interp1d(np.linspace(0,1,len(z)),z,axis=0)(np.linspace(0,1,L)).astype('f')
def enroll(xs):
    sig=[]
    for x in xs:
        a,b,c=bounds(x)
        sig.append(normalize(warp(features(x[a-320:c+2240])[0],64)))
    return normalize(np.mean(sig,axis=0))
def scores(x,ref):
    # frame times (i+3)/100. Streaming equivalent needs <=0.90s history. Skip below -50 dBFS.
    z,power=features(x)
    dots=np.zeros(len(z))
    wsum=np.r_[0.,power.cumsum()]
    sm=np.vstack([np.zeros(z.shape[1]),z.cumsum(0,dtype=float)])
    sq=np.r_[0.,(z.astype(float)**2).sum(1).cumsum()]
    for L in durations:
        idx=np.flatnonzero(wsum[L:]-wsum[:-L] > L*1e-5)
        if not len(idx):continue
        filt=normalize(warp(ref,L)).reshape(-1)
        den=(sq[idx+L]-sq[idx]-((sm[idx+L]-sm[idx])**2).sum(1)/L)**.5
        vw=sliding_window_view(z,L,axis=0).transpose(0,2,1)
        for j in range(0,len(idx),512):
            ids=idx[j:j+512]
            num=vw[ids].reshape(len(ids),-1)@filt
            dots[ids+L-1]=np.maximum(dots[ids+L-1],num/np.maximum(den[j:j+512],1e-6))
    return np.minimum(dots[1:],dots[:-1])
def peak(x,ref):
    s=scores(np.pad(x,16000),ref)
    return float(s.max())
def controls(xs):
    pairs=[parts(x) for x in xs]
    # unvoiced padding matches standalone positives in calibration
    return { 'A':[a for a,b in pairs], 'B':[b for a,b in pairs], 'BA':[np.r_[b,a] for a,b in pairs],
             'reversed':[np.r_[a,b][::-1] for a,b in pairs],
             'AA':[np.r_[a,a] for a,b in pairs], 'BB':[np.r_[b,b] for a,b in pairs],
             'prompt':[x[19200:26400] for x in xs] }
def calibrate(train,dev,extra):
    ref=enroll(train)
    pos=[peak(np.hstack(parts(x)),ref) for x in dev]
    neg={k:[peak(y,ref) for y in v] for k,v in {**controls(dev),'extra':extra}.items()}
    hi=max(map(max,neg.values()))
    # only development recordings set the threshold
    th=round(.5*(min(pos)+hi),3)
    print('dev pos',np.round(pos,3),'dev neg max',{k:round(max(v),3) for k,v in neg.items()},'threshold',th)
    return ref,th
def main():
    extra=[read(f) for f in files('neg_tts_other/*.aiff')]
    ref,th=calibrate(real[:18],real[18:24],extra)
    np.savez(here/'owner.npz',ref=ref,threshold=th,durations=durations)
    test=real[24:]
    clean=[np.hstack(parts(x)) for x in test]
    out={}
    def report(name,z):
        q=np.array(z)
        print(name,len(q),'fire',sum(q>=th),'min med max',np.round([q.min(),np.median(q),q.max()],4),'values' if len(q)<=10 else '',np.round(q,4) if len(q)<=10 else '',flush=True)
        out[name]=q.tolist()
    def group(name,xs):report(name,[peak(x,ref) for x in xs])
    group('test full',test)
    group('test trimmed',clean)
    group('test 1.65..3.35',list(map(wide,test)))
    for k,v in controls(test).items():group(k,v)
    group('test no phrase',[np.r_[x[:26400],np.zeros(28000),x[54400:]] for x in test])
    group('quiet room from 2.5s',[room[40000:]])
    group('entire room',[room])
    group('10 other owner',speech)
    group('39 Piper confusers',map(read,files('pilot/confusers/*.wav')))
    group('30 ordinary Piper',map(read,files('pilot/neg_tars/*.wav')))
    group('100 exact Piper',map(read,files('pilot/pos_exact/*.wav')[500:]))
    group('400 libri',map(read,files('neg_libri/*.flac')))
    # Continuous concatenation with natural quiet, no knowledge of timing. Randomly offset clean words.
    rng=np.random.default_rng(503)
    def bg(n):
        k=rng.integers(sr*10,len(room)-n)
        return room[k:k+n]
    def inject(x,n,snr):
        y=np.asarray(n)
        return x+y*(rms(x)/rms(y))*10**(-snr/20)
    mixed=[]
    for x in clean:
        mixed.append(np.r_[bg(int(rng.uniform(.55,2.1)*sr)),x,bg(sr)])
    group('test random quiet',mixed)
    for snr in (20,10,5):
        group('room mix '+str(snr),[inject(x,bg(len(x)),snr) for x in clean for i in range(10)])
    for snr in (20,10,5):
        sounds=[]
        for x in clean:
            for y in speech:
                off=rng.integers(40000,72000)
                sounds.append(inject(x,y[off:off+len(x)],snr))
        group('speech mix '+str(snr),sounds)
    for speed in (.90,1.10):group('speed '+str(speed),[resample_poly(x,100,int(speed*100)) for x in clean])
    for gain in (-12,6):group('gain '+str(gain),[x*10**(gain/20) for x in clean])
    # Hard partial controls: an owner syllable adjacent to a different owner sentence segment.
    for label in ('A+other','other+B'):
        sounds=[]
        for x in test:
            a,b=parts(x)
            for y in speech:
                for pos in (40000,52000,64000):
                    keep=b if label=='A+other' else a
                    seg=y[pos:pos+len(keep)]
                    seg=seg*(rms(keep)/rms(seg))
                    sounds.append(np.r_[a,seg] if label=='A+other' else np.r_[seg,b])
        group(label,sounds)
    (here/'template_scores.json').write_text(json.dumps(out,indent=1))
    # Secondary blocked CV over all thirty. Fixed protocol, training/dev separate for each fit.
    for k in range(5):
        order=np.roll(np.arange(30),-6*k)
        r,t=calibrate([real[i] for i in order[:18]],[real[i] for i in order[18:24]],extra)
        testfold=[real[i] for i in order[24:]]
        print('fold',order[24:],'full',np.round([peak(x,r) for x in testfold],3),'isolated',np.round([peak(np.hstack(parts(x)),r) for x in testfold],3),'partial/swap max',round(max(peak(y,r) for v in controls(testfold).values() for y in v),3))
if __name__=='__main__': main()
