from overshoot import *
import re
def loud(pcm,rate=48000):
    proc=sp.run(['ffmpeg','-hide_banner','-nostats','-f','s16le','-ar',str(rate),'-ac','1','-i','pipe:0','-af','loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],input=pcm,capture_output=True,check=True,timeout=12)
    d=json.loads(re.search(rb'\{[^{}]*"input_i"[^{}]*\}',proc.stderr).group())
    return float(d['input_i']), float(d['input_tp'])
if __name__=='__main__':
    clips=sorted(Path('src22').glob('*.wav'))
    for p in clips:
        pcm=read(p)
        ref=ff(pcm,'aresample=48000','f64le')
        y=ff(pcm,'aresample=48000,alimiter=limit=0.98:attack=2:release=40:level=0:latency=1','s16le')
        before=loud(pcm,22050)
        after=loud(y.tobytes())
        n=min(len(y),len(ref))
        dif=np.abs(y[:n]/32768.0-ref[:n])
        print(p.name,len(y)-len(ref), 'native',before,'guarded',after,'p',round(max(abs(y))/32768.0,6),'fraction > 2 LSB',round(float(np.mean(dif>2/32768)),5),'delta LU',round(after[0]-before[0],3), flush=True)
