"""Secondary blocked cross-validation. Each owner phrase appears once as a test example.
Treat as exploratory, not blind. Shared nuisance files, overlaps between folds."""
import learned as alg
from clips import *
from contextlib import redirect_stdout
from io import StringIO
import json
out=[]
for k in range(5):
    rid=np.roll(np.arange(30),-6*k)
    sid=np.roll(np.arange(10),-2*k)
    alg.real=[real[i] for i in rid]
    alg.speech=[speech[i] for i in sid]
    ref=alg.enroll(alg.real[:18])
    with redirect_stdout(StringIO()): W=alg.fit_words()
    def get(x):return alg.detect(np.pad(x,sr),ref,W)
    def evaluate(xs):return np.array([alg.scoretrace(get(x)).max() for x in xs])
    dev=alg.real[18:24]
    pos=evaluate(dev)
    neg={k:evaluate(xs) for k,xs in {**alg.controls(dev),**alg.hybrids(dev,alg.speech[5:7],20,881),'other':alg.speech[5:7]}.items()}
    th=round(max(0.,(min(pos)+max(0.,max(map(max,neg.values()))))/2),2)
    test=alg.real[24:]
    checked={'full':test,'trimmed':[np.hstack(parts(x)) for x in test],'no prompt':[alg.wide(x) for x in test],
             'owner negative':alg.speech[7:],'room':[room[:sr*4]],**alg.controls(test),
             **alg.hybrids(test,alg.speech[7:],10,82+k)}
    vals={name:evaluate(xs) for name,xs in checked.items()}
    print('fold',k,'ids',rid[24:],'neg',sid[7:],'th',th,'dev min/max',round(min(pos),2),round(max(map(max,neg.values())),2),'scores',vals['full'].round(2),'no prompt',vals['no prompt'].round(2),'room',vals['room'].round(2),'fires',{name:int(sum(v>=th)) for name,v in vals.items()},flush=True)
    out.append((th,vals))
for name in out[0][1]:
    print(name,sum(sum(v[name]>=th) for th,v in out),'/',sum(len(v[name]) for th,v in out))
(here/'blocked.json').write_text(json.dumps([(t,{k:q.tolist() for k,q in v.items()}) for t,v in out],indent=1))
