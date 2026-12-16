from render import *
from measure import pitch
from scipy.signal import correlate,correlation_lags,welch
rate=22050
def stage(x,g):
    run=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar','22050','-ac','1','-i','pipe:0','-af',g,'-f','f64le','-ar','22050','pipe:1'],input=tts.floats_to_pcm16(x),capture_output=True,check=True,timeout=10)
    return np.frombuffer(run.stdout,'<f8')
classic=dict(tts._filter_stages(configs['classic']))
tars=dict(tts._filter_stages(configs['tars']))
results={}
# Probe the isolated flanger with impulses 20 ms apart through a full 2.5 s sweep.
ticks=np.arange(0,rate*2.5,441,dtype=int)
x=np.zeros(rate*3)
x[ticks]=0.25
y=stage(x,classic['flanger'])
delays=[]
contrasts=[]
for i in ticks:
    pulse=y[i:i+441]
    delay=np.argmax(abs(pulse[80:]))+80
    delays.append(delay/rate*1000)
    mag=abs(np.fft.rfft(pulse,n=8192))
    freq=np.fft.rfftfreq(8192,1/rate)
    region=mag[(freq>=100)&(freq<=4000)]
    contrasts.append(20*np.log10(max(region)/min(region)))
print('flanger delay ms min/max + median ripple dB, 100-4000 Hz',min(delays),max(delays),np.median(contrasts))
results['flanger']=dict(min_delay_ms=float(min(delays)),max_delay_ms=float(max(delays)),median_ripple_dB=float(np.median(contrasts)))
# Isolate ring from pitch, equalizers, dynamics. Coherent 1kHz input, 1s interior.
t=np.arange(rate*3)/rate
tone=0.25*np.sin(2*np.pi*1000*t)
for nm,graph in [('bypass','anull'),('ring',tars['aeval'])]:
    y=stage(tone,graph)
    sp=abs(np.fft.rfft(y[rate:2*rate]))
    lo,hi=20*np.log10(sp[[968,1032]]/sp[1000])
    print(nm,'sidebands dBc at 968, 1032',lo,hi)
    results[nm]=[float(lo),float(hi)]
# Tone confounds removed for the two pitch algorithms, only pitch on identical voice.
orig=np.frombuffer(read(Path('src22/sp0.wav')),dtype='<i2').astype(float)/32767
r=stage(0.5*orig,classic['rubberband'])
s=np.frombuffer(subprocess.run(['sox','-R','-v','0.5','src22/sp0.wav','-t','f64','-','pitch','-50'], stdout=subprocess.PIPE, check=True,timeout=10).stdout,dtype='<f8')
def pair(a,b):
    cor=correlate(a,b,mode='full',method='fft')
    lags=correlation_lags(len(a),len(b))
    m=np.abs(lags)<rate//4
    k=lags[m][np.argmax(cor[m])]
    a,b=a[max(0,k):],b[max(0,-k):]
    n=min(len(a),len(b))
    return float(np.corrcoef(a[:n],b[:n])[0,1]),float(k*1000/rate)
print('pitch only input/Rubber Band/SoX f0',pitch(0.5*orig,rate),pitch(r,rate),pitch(s,rate),'r / lag ms',pair(r,s))
results['pitch_only']=dict(input=pitch(0.5*orig,rate),rubberband=pitch(r,rate),sox=pitch(s,rate),r_and_lag_ms=pair(r,s))
def db(x): return 20*np.log10(max(1e-10,x))
def crest(x):return db(np.max(np.abs(x))/np.sqrt(np.mean(x*x)))
def band(x):
    freq,p=welch(x,rate,nperseg=2048)
    return 10*np.log10(sum(p[(freq>=4800)&(freq<=10000)])/sum(p[(freq>=80)&(freq<4800)]))
# Same stimulus, compare each v5 stage with the prefix immediately before it.
prefix=[]
results['v5']={}
for name,g in [('input','anull')]+tts._filter_stages(configs['tars']):
    if name=='aresample':break
    prefix.append(g)
    y=stage(orig,','.join(prefix))
    print(name, 'crest dB',round(crest(y),2),'band ratio dB', round(band(y),2))
    results['v5'][g]=dict(crest=float(crest(y)),band_ratio=float(band(y)))
Path('stages.json').write_text(json.dumps(results,indent=2))
