from clips import *
from scipy.signal import welch,find_peaks,correlate
from itertools import combinations
from collections import Counter
from hashlib import sha256
def summary(x):return np.round(np.percentile(x,[0,5,50,95,100]),5)
def spectrum(x,r=16000):
    f,v=welch(x,r,nperseg=4096,noverlap=2048)
    peaks=find_peaks(v,distance=10)[0]
    top=peaks[np.argsort(v[peaks])[::-1][:6]]
    print('RMS',round(db(x),3),'peaks',f[top].round(1),'%power for bands 0,100,300,1000,3000,8000 Hz',np.round(np.histogram(f,[0,100,300,1000,3000,8000],weights=v)[0]*100/v.sum(),2))
def similarity(xs):
    corr=[]
    for a,b in combinations(xs,2):
        a,b=a.astype(float),b.astype(float)
        cc=correlate(a,b,method='fft')
        cc=cc[len(a)-1-640:len(a)+640]/(np.linalg.norm(a)*np.linalg.norm(b))
        corr.append(abs(cc).max())
    print('distinct',len(set(sha256(v.tobytes()).hexdigest() for v in xs)),'/ pairwise max absolute xcorr +/-40ms',summary(corr),'pairs above 0.65',sum(v>.65 for v in corr))
print('Min p05 median p95 max')
for f in files('neg_noise/*wav'):print(f.name,sha256(f.read_bytes()).hexdigest())
x,r=sf.read(files('neg_noise/*full*')[0])
v=env(x,4800)
print('48kHz length',len(x)/r,'env 100ms',summary(v),'bins over -45dB',np.flatnonzero(v>-45)/10)
print('48kHz energy ratios 1.5..2 / first2, 1.4..2.5 / all',np.sum(x[72000:96000]**2)/np.sum(x[:96000]**2),np.sum(x[67200:120000]**2)/np.sum(x**2))
print('level first 1.5 / next .5 / rest from 2.5',db(x[:72000]),db(x[72000:96000]),db(x[120000:]))
print('steady background 100ms stats',summary(v[25:]),'nonoverlap 5s RMS from 5s',summary(env(x[5*r:],5*r)))
for tag,a in [('initial',room[:24000]),('event',room[24000:34400]),('post',room[40000:]),('pre real',np.hstack([x[:16000] for x in real])),('tail real',np.hstack([x[-9600:] for x in real])),('pre other',np.hstack([x[:16000] for x in speech]))]:
    print(tag,end=' ');spectrum(a)
y=[sf.read(f)[0] for f in files('pos_real/*.wav')]
print('48kHz: maxabs',max(np.max(abs(x)) for x in y),'count rail',sum(np.sum((x>=32767/32768)|(x<=-1)) for x in y),'max abs DC',max(abs(np.mean(x)) for x in y))
for tag,z in [('pre',[x[:16000] for x in real]),('tail',[x[-9600:] for x in real]),('prompt',[x[19200:26400] for x in real]),('prompt other',[x[19200:26400] for x in speech]),('phrase',[x[bounds(x)[0]:bounds(x)[2]] for x in real])]:
    print(tag,'RMS',summary([db(x) for x in z]),'10ms peak RMS',summary([env(x).max() for x in z]),'above -45 dBFS',sum(env(x).max()>-45 for x in z))
    if tag!='phrase':similarity(z)
print('Prompt louder than words RMS 10 ms',sum(env(x[19200:26400]).max()>env(x[26400:]).max() for x in real))
print('Phrase times',summary([bounds(x)[0]/sr for x in real]),summary([bounds(x)[-1]/sr for x in real]))
print('prompt in trim')
for k,seq in [('real24',real[:24]),('real30',real),('other',speech),('libri200',list(map(read,files('neg_libri/*.flac')[:200]))),('piper500',list(map(read,files('pilot/pos_exact/*.wav')[:500]))),('nt15',list(map(read,files('pilot/neg_tars/*.wav')[:15])))]:
    spans=[]
    for x in seq:
        e=np.convolve(abs(x),np.ones(320)/320,mode='same')
        idx=np.flatnonzero(e>.01)
        spans.append((max(0,idx[0]-1600),min(len(x),idx[-1]+1600)) if idx.size else (0,len(x)))
    dur=np.diff(spans).ravel()/sr
    print(k,'trim begins before 1.65',sum(i<26400 for i,j in spans),'dur',summary(dur),'longer 2s',sum(dur>2))
print('speaker counts',Counter(f.name.split('-')[0] for f in files('neg_libri/*.flac')))
print('Libri seconds',sum(sf.info(f).duration for f in files('neg_libri/*.flac')))
