from clips import *
from openwakeword.model import Model
np.random.seed(550)
m=Model(wakeword_models=[str(data/'pilot/feat/hey_tars_matched_acav.onnx')],inference_framework='onnx')
q=room[60*sr:80*sr]
def scores(x):
    u=40*1280
    pcm=(32767*np.clip(np.r_[q[:u],x,q[u:u+(-len(x))%1280+28*1280]],-1,1)).astype('int16').reshape(-1,1280)
    return np.array([next(iter(m.predict(z).values())) for z in pcm])[40:]
def report(label,seq):
    s=[scores(x) for x in seq]
    a=np.array([v.max() for v in s])
    b=np.array([np.minimum(v[:-1],v[1:]).max() for v in s])
    print(label,len(a),'>=0.5',sum(a>=.5),'two',sum(b>=.5),'min med max',np.round([a.min(),np.median(a),a.max()],4),'last six',a[-6:].round(3),flush=True)
def replace(x,i,j):
    out=x.copy()
    out[int(i*sr):int(j*sr)]=q[:int(j*sr)-int(i*sr)]
    return out
def delpart(x,which):
    a,b,c=bounds(x)
    y=x.copy()
    if which=='A':y[a-800:b]=q[:b-a+800]
    else:y[b:c+2560]=q[:c+2560-b]
    return y
def main():
    for name,func in [('full',lambda x:x),('no prompt',lambda x:replace(x,1.2,1.65)),('no phrase',lambda x:replace(x,1.65,3.4)),('only prompt',lambda x:x[19200:26400]),('pre',lambda x:x[:19200]),('tail',lambda x:x[-9600:]),('only phrase',lambda x:np.r_[parts(x)]),('no Hey',lambda x:delpart(x,'A')),('no TARS',lambda x:delpart(x,'B')),('only Hey',lambda x:parts(x)[0]),('only TARS',lambda x:parts(x)[1]),('swapped',lambda x:np.hstack(parts(x)[::-1])),('time reversed',lambda x:np.hstack(parts(x))[::-1])]:
        report(name,[func(x) for x in real])
    report('neg speech prompt',[x[19200:26400] for x in speech])
    report('matched duration speech',[x[i:i+11200] for x in speech for i in range(40000,88000,16000)])
    report('held-out Libri short',[read(f)[8000:19200] for f in files('neg_libri/*flac')[200:320]])
    for i in (2.6,2.9,3.2):
        report('real muted before '+str(i),[np.r_[np.zeros(round(sr*i)),x[round(sr*i):]] for x in real[24:]])
if __name__=='__main__':main()
