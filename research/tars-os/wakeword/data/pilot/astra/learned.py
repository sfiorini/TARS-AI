"""Two-pass owner spotter, exploratory. Run from tools/wakeword with .venv/bin/python data/pilot/astra/learned.py.
Enroll only w00..17. Train word verifiers using unrelated speech s00..04 and auxiliary AIFF files.
Calibrate w18..23 and s05..06. Test w24..29 and s07..09. Libri, Piper and room event excluded from fitting.
"""
from template import *
from sklearn.linear_model import LogisticRegression
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly
from collections import Counter
from time import perf_counter
# Coarse proposal cutoff and frame persistence fixed before development scoring.
cutoff=.68
def desc(z):
    # A sequence of broad envelope shapes and their level variation
    v=np.maximum(z,z.max(-1,keepdims=True)-44.)
    v=gaussian_filter1d(v,.8,axis=-1)
    v-=v.mean(-1,keepdims=True)
    v=v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),3.)
    return v
def subword(z,side):
    # pool four successive time bins separately for each word
    a,b=[(.0,.36),(.38,.96)][side]
    sub=z[:,round(a*z.shape[1]):round(b*z.shape[1])]
    return np.stack([f.mean(1) for f in np.array_split(sub,4,axis=1)],axis=1).reshape(len(z),-1)
def fit_words():
    rng=np.random.default_rng(12345)
    negsp=[x[round(2.35*sr):round(5.3*sr)] for x in speech[:5]]+[read(f) for f in files('neg_tts_other/*.aiff')]
    bg=room[sr*10:sr*60]
    def add(x):
        if rng.uniform()<.4:return x
        back=bg if rng.uniform()>.35 else negsp[rng.integers(0,len(negsp))]
        j=rng.integers(0,len(back)-len(x))
        y=back[j:j+len(x)]
        return x+10**(-rng.uniform(9,30)/20)*y*(rms(x)/rms(y))
    def extract(x,a,L):
        xx=x[a:a+L]
        return warp(desc(features(add(xx))[0]),64)
    pos=[]
    for x in real[:18]:
        a,b,c=bounds(x)
        for _ in range(48):
            start=a-320+rng.integers(-420,420)
            stop=c+2240+rng.integers(-720,720)
            pos.append(extract(x,start,stop-start))
    neg=[]
    for i,x in enumerate(negsp):
        for _ in range(450 if i<5 else 55):
            L=rng.integers(8500,13200)
            if len(x)<=L:continue
            a=rng.integers(0,len(x)-L)
            neg.append(extract(x,a,L))
    # Include reversed words and repeated words from enrollment as distractors.
    other=[]
    for x in real[:18]:
        a,b=parts(x)
        for _ in range(12):
            other.append(warp(desc(features(add(np.r_[b,a]))[0]),64))
    w=[]
    for side in (0,1):
        A=subword(np.stack(pos),side)
        B=subword(np.stack(neg+other),side)
        X=np.r_[A,B].astype(float)
        y=np.r_[np.ones(len(A)),np.zeros(len(B))]
        model=LogisticRegression(C=10,class_weight='balanced',max_iter=1000).fit(X,y)
        w.append(np.r_[model.coef_[0],model.intercept_])
        print('trained',side,len(A),len(B),np.percentile(model.decision_function(A),[0,5,50]).round(3),np.percentile(model.decision_function(B),[50,95,100]).round(3))
    return np.stack(w)
def detect(x,ref,W):
    z,power=features(x)
    wsum=np.r_[0.,power.cumsum()]
    sm=np.vstack([np.zeros(z.shape[1]),z.cumsum(0,dtype=float)])
    sq=np.r_[0.,(z.astype(float)**2).sum(1).cumsum()]
    active=[]
    for L in durations:
        idx=np.flatnonzero(wsum[L:]-wsum[:-L] > L*1e-5)
        if not len(idx):continue
        filt=normalize(warp(ref,L)).reshape(-1)
        den=np.sqrt(np.maximum(1e-10,sq[idx+L]-sq[idx]-((sm[idx+L]-sm[idx])**2).sum(1)/L))
        vw=sliding_window_view(z,L,axis=0).transpose(0,2,1)
        for j in range(0,len(idx),512):
            ids=idx[j:j+512]
            num=vw[ids].reshape(len(ids),-1)@filt
            a=num/den[j:j+512]
            if not (a>=cutoff).any():continue
            ok=ids[a>=cutoff]
            u=desc(vw[ok])
            logits=[subword(u,k)@w[:-1]+w[-1] for k,w in enumerate(W)]
            active.append(np.column_stack([ok+L-1,a[a>=cutoff],*logits,np.full(len(ok),L)]))
    return np.vstack(active) if active else np.empty((0,5))
def scoretrace(s):
    # Require both classifiers and NCC on the same alignment, two consecutive 10 ms steps.
    if not len(s):return np.array([-100.])
    y=np.full(int(s[:,0].max()+1),-100.)
    np.maximum.at(y,s[:,0].astype(int),s[:,2:4].min(1))
    return np.minimum(y[1:],y[:-1])
def hybrids(xs,others,n,seed):
    rng=np.random.default_rng(seed)
    out={'A+other':[],'other+B':[]}
    for x in xs:
        a,b=parts(x)
        for y in others:
            for keep,key in [(a,'other+B'),(b,'A+other')]:
                for _ in range(n):
                    pos=rng.integers(40500,69000)
                    seg=y[pos:pos+len(keep)]
                    seg=seg*(rms(keep)/rms(seg))*10**(rng.uniform(-6,6)/20)
                    gap=room[100*sr:100*sr+rng.integers(0,1120)]
                    out[key].append(np.r_[a,gap,seg] if key=='A+other' else np.r_[seg,gap,b])
    return out
def augment(xs,others,seed):
    rng=np.random.default_rng(seed)
    clean=[np.hstack(parts(x)) for x in xs]
    def bg(n):
        k=rng.integers(sr*110,len(room)-n)
        return room[k:k+n]
    def inject(x,n,snr):
        return x+n*(rms(x)/rms(n))*10**(-snr/20)
    out={'full':xs,'trimmed':clean,'random quiet':[np.r_[bg(int(rng.uniform(.4,2.1)*sr)),x,bg(sr)] for x in clean]}
    for snr in (20,10,5):
        out['room mix '+str(snr)]=[inject(x,bg(len(x)),snr) for x in clean for i in range(10)]
        sounds=[]
        for x in clean:
            for i in range(10):
                y=others[rng.integers(len(others))]
                off=rng.integers(40000,69000)
                sounds.append(inject(x,y[off:off+len(x)],snr))
        out['speech mix '+str(snr)]=sounds
    return out
def main():
    start=perf_counter()
    ref=enroll(real[:18])
    W=fit_words()
    def get(x):return detect(np.pad(x,sr),ref,W)
    def evaluate(xs):return np.array([scoretrace(get(x)).max() for x in xs])
    dev=real[18:24]
    pos=evaluate(dev)
    neg={k:evaluate(xs) for k,xs in {**controls(dev),**hybrids(dev,speech[5:7],20,881),'other':speech[5:7]}.items()}
    print('dev clean',pos.round(3),'dev neg max',{k:round(float(v.max()),3) for k,v in neg.items()})
    # Split the gap when possible. Never accept if either word is below the logistic decision boundary.
    th=round(max(0.,(min(pos)+max(0.,max(map(max,neg.values()))))/2),2)
    print('threshold',th,flush=True)
    np.savez(here/'spotter.npz',ref=ref,W=W,threshold=th,cutoff=cutoff,durations=durations)
    result={}
    def report(name,xs):
        q=evaluate(xs)
        print(name,len(q),'fire',sum(q>=th),'at zero',sum(q>=0),'max',round(q.max(),3),q.round(3) if len(q)<=6 else '',flush=True)
        result[name]=q.tolist()
    test=real[24:]
    for k,xs in augment(test,speech[7:],3742).items():report(k,xs)
    for k,xs in controls(test).items():report(k,xs)
    report('no prompt',[wide(x) for x in test])
    report('no words',[np.r_[x[:26400],np.zeros(28000),x[54400:]] for x in test])
    report('s07..09',speech[7:])
    report('s00..06 (train/dev)',speech[:7])
    for k,xs in hybrids(test,speech[7:],40,25919).items():report(k+' fresh test',xs)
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
        report(label+' original challenge includes train/dev speakers clips',sounds)
    report('room',[room])
    report('from 2.5',[room[40000:]])
    report('confusers',map(read,files('pilot/confusers/*.wav')))
    report('ordinary Piper',map(read,files('pilot/neg_tars/*.wav')))
    report('exact Piper',map(read,files('pilot/pos_exact/*.wav')[500:]))
    report('libri',map(read,files('neg_libri/*.flac')))
    (here/'learned_scores.json').write_text(json.dumps(result,indent=1))
    print('seconds',round(perf_counter()-start,2))
if __name__=='__main__':main()
