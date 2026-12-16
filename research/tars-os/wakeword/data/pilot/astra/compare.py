"""Fixed operating point for a restricted MVP. Exploratory comparison, not an independent test set."""
from clips import *
import learned as alg
from spot import OwnerSpotter
from contextlib import redirect_stdout
from io import StringIO
from time import perf_counter
import json
def export():
    with np.load(here/'spotter.npz') as model,np.load(here/'owner.npz') as t:
        assert np.allclose(t['ref'],model['ref'])
        np.savez(here/'spot.npz',W=model['W'],ref=model['ref'],threshold=0.,cutoff=t['threshold'],durations=model['durations'],mel=alg.mel)
def main():
    start=perf_counter()
    export()
    det=OwnerSpotter()
    print('deployment settings: template',det.cutoff,'min word logit',det.threshold)
    test=real[24:]
    def report(name,xs):
        hits=[det.events(x) for x in xs]
        print(name,len(hits),sum(bool(v) for v in hits),'events',sum(map(len,hits)),hits if len(hits)<=6 else '',flush=True)
        return hits
    results={}
    for k,xs in alg.augment(test,speech[7:],3742).items():results[k]=report(k,xs)
    for k,xs in alg.controls(test).items():results[k]=report(k,[np.pad(x,sr) for x in xs])
    results['no words']=report('no words',[np.r_[x[:26400],np.zeros(28000),x[54400:]] for x in test])
    results['other']=report('other held-out',speech[7:])
    for k,xs in alg.hybrids(test,speech[7:],40,25919).items():results[k]=report(k,[np.pad(x,sr) for x in xs])
    results['room']=report('room',[room])
    print('block size validation')
    for x in [room[:sr*5],*test]:
        assert det.events(x,block=1280)==det.events(x)
    # Continuous streams without leading/trailing resets, all boundaries included.
    for pattern in ['pilot/neg_tars/*.wav','pilot/confusers/*.wav','pilot/pos_exact/*.wav','neg_libri/*.flac']:
        fs=files(pattern)
        if 'pos_exact' in pattern:fs=fs[500:]
        x=np.hstack([read(f) for f in fs])
        hits=det.events(x)
        print('continuous',pattern,len(fs),len(x)/sr,'seconds',len(hits),'events',hits[:10],flush=True)
        results[pattern]=hits
    rng=np.random.default_rng(221)
    burst=[]
    for x in test:
        y=np.hstack(parts(x))
        for _ in range(30):
            off=rng.integers(sr*110,len(room)-3*sr)
            frame=room[off:off+3*sr].copy()
            idx=rng.integers(0,sr*2)
            frame[idx:idx+len(y)]=y
            burst.append((frame,idx/sr))
    hits=[det.events(x) for x,offset in burst]
    print('3s trials',len(hits),'hits',sum(bool(h) for h in hits),'times relative to inserted cut',np.round(np.percentile([h[0]-o for h,(_,o) in zip(hits,burst) if h],[0,50,100]),3))
    results['trials']=hits
    (here/'compare.json').write_text(json.dumps(results,indent=1))
    print('blocked CV, fixed .75 / 0. Repeated fits, same settings chosen after inspecting single-split failures.')
    base=OwnerSpotter()
    allcounts=[]
    for k in range(5):
        rid=np.roll(np.arange(30),-6*k)
        sid=np.roll(np.arange(10),-2*k)
        alg.real=[real[i] for i in rid]
        alg.speech=[speech[i] for i in sid]
        ref=alg.enroll(alg.real[:18])
        with redirect_stdout(StringIO()):W=alg.fit_words()
        alg.cutoff=.75
        def check(x):
            v=alg.scoretrace(alg.detect(np.pad(x,sr),ref,W)).max()>=0
            if k==0:assert v==bool(base.events(np.pad(x,sr)))
            return v
        test=alg.real[24:]
        checked={'full':test,'trimmed':[np.hstack(parts(x)) for x in test],'other':alg.speech[7:],'room':[room[:sr*4]],**alg.controls(test),**alg.hybrids(test,alg.speech[7:],10,82+k)}
        counts={name:sum(check(x) for x in xs) for name,xs in checked.items()}
        allcounts.append(counts)
        print(k,rid[24:],{name:int(q) for name,q in counts.items()},flush=True)
    print('total',{name:int(sum(c[name] for c in allcounts)) for name in allcounts[0]})
    print('seconds',round(perf_counter()-start,2))
if __name__=='__main__':main()
