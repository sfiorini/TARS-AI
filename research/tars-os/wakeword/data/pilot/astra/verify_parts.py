"""Second pass: score both vowel regions so a good suffix cannot make up for an unrelated onset.
Exploratory, because the first splice challenge exposed this failure mode.
"""
from template import *
# Bound the influence of noise in low-energy bands. Model the vocal tract shape, including upper formants.
def shape(z):
    v=z[:,:27].copy()
    v=np.maximum(v,v.max(1,keepdims=True)-40)
    v=v-v.mean(1,keepdims=True)
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),.001)
def train_vowels(train):
    rows=[]
    for x in train:
        a,b,c=bounds(x)
        z=shape(features(x[a-320:c+2240])[0])
        rows.append(warp(z,64))
    return np.mean(rows,axis=0)
def stages(x,ref,vowels,low=.65):
    z,power=features(x)
    wsum=np.r_[0.,power.cumsum()]
    sm=np.vstack([np.zeros(z.shape[1]),z.cumsum(0,dtype=float)])
    sq=np.r_[0.,(z.astype(float)**2).sum(1).cumsum()]
    active=[]
    for L in durations:
        idx=np.flatnonzero(wsum[L:]-wsum[:-L] > L*1e-5)
        if not len(idx):continue
        filt=normalize(warp(ref,L)).reshape(-1)
        den=(sq[idx+L]-sq[idx]-((sm[idx+L]-sm[idx])**2).sum(1)/L)**.5
        vw=sliding_window_view(z,L,axis=0).transpose(0,2,1)
        for j in range(0,len(idx),512):
            ids=idx[j:j+512]
            num=vw[ids].reshape(len(ids),-1)@filt
            a=num/np.maximum(den[j:j+512],1e-6)
            if not (a>=low).any():continue
            ok=ids[a>=low]
            u=shape(vw[ok].reshape(-1,32)).reshape(len(ok),L,-1)
            f=warp(vowels,L)
            partscores=[]
            for r,s in [(.04,.30),(.41,.72)]:
                t=slice(round(L*r),round(L*s))
                w=f[t]/np.maximum(.001,np.linalg.norm(f[t],axis=1,keepdims=True))
                partscores.append((u[:,t]*w).sum(2).mean(1))
            active.append(np.column_stack([ok+L-1,a[a>=low],*partscores,np.full(len(ok),L)]))
    return np.vstack(active) if active else np.empty((0,5))
def collapse(s,thresholds):
    if len(s)==0:return 0.
    valid=s[np.all(s[:,2:4]>=np.array(thresholds),1)]
    if not len(valid):return 0.
    y=np.zeros(int(valid[:,0].max()+1))
    np.maximum.at(y,valid[:,0].astype(int),valid[:,1])
    return float(np.minimum(y[1:],y[:-1]).max(initial=0))
def atpeak(s):
    if not len(s):return np.zeros(4)
    return s[np.argmax(s[:,1]),1:]
def fit():
    a=np.load(here/'owner.npz')
    ref,th=a['ref'],float(a['threshold'])
    v=train_vowels(real[:18])
    def get(x):
        return stages(np.pad(x,sr),ref,v)
    dev=np.array([atpeak(get(np.hstack(parts(x)))) for x in real[18:24]])
    loo=np.array([atpeak(stages(np.hstack(parts(x)),enroll(real[:i]+real[i+1:18]),train_vowels(real[:i]+real[i+1:18]))) for i,x in enumerate(real[:18])])
    print('LOO enrollment',loo.round(3),'dev',dev.round(3))
    # lower tolerance per vowel, using only the first 24 clips
    thresholds=np.floor((np.minimum(loo[:,1:3].min(0),dev[:,1:3].min(0))-.035)*100)/100
    print('vowel gates',thresholds,'template',th)
    np.savez(here/'two_stage.npz',ref=ref,vowels=v,thresholds=thresholds,threshold=th,durations=durations)
    return get,thresholds,th
def main():
    get,gates,th=fit()
    test=real[24:]
    clean=[np.hstack(parts(x)) for x in test]
    results={}
    def group(name,xs):
        s=[get(x) for x in xs]
        g=np.array([collapse(t,gates) for t in s])
        h=np.array([collapse(t,[0,0]) for t in s])
        print(name,'n',len(g),'raw',sum(h>=th),'verified',sum(g>=th),'max',g.max().round(4),'gate scores' if len(g)<=6 else '',np.array([atpeak(t) for t in s]).round(3) if len(g)<=6 else '',flush=True)
        results[name]={'verified':g.tolist(),'whole':h.tolist()}
    group('test full',test)
    group('test trimmed',clean)
    group('room',[room])
    group('room from 2.5',[room[40000:]])
    for k,v in controls(test).items():group(k,v)
    group('owner other',speech)
    group('confusers',map(read,files('pilot/confusers/*.wav')))
    group('ordinary Piper',map(read,files('pilot/neg_tars/*.wav')))
    group('exact Piper',map(read,files('pilot/pos_exact/*.wav')[500:]))
    group('libri',map(read,files('neg_libri/*.flac')))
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
    rng=np.random.default_rng(503)
    def bg(n):
        k=rng.integers(sr*10,len(room)-n)
        return room[k:k+n]
    def inject(x,n,snr):
        return x+n*(rms(x)/rms(n))*10**(-snr/20)
    mixed=[np.r_[bg(int(rng.uniform(.55,2.1)*sr)),x,bg(sr)] for x in clean]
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
    # Fresh random truncations, varied positions and gaps, independent seed
    for label in ['A+other','other+B']:
        sounds=[]
        for x in test:
            a,b=parts(x)
            for y in speech:
                for _ in range(10):
                    pos=rng.integers(40500,69000)
                    keep=b if label=='A+other' else a
                    seg=y[pos:pos+len(keep)]
                    seg=seg*(rms(keep)/rms(seg))*10**(rng.uniform(-6,6)/20)
                    gap=bg(rng.integers(0,1120))
                    sounds.append(np.r_[a,gap,seg] if label=='A+other' else np.r_[seg,gap,b])
        group(label+' random',sounds)
    (here/'verify_scores.json').write_text(json.dumps(results,indent=1))
if __name__=='__main__':main()
