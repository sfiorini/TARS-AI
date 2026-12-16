from render import *
groups={}
for speaker in (0,5):
    for group,nn in [('s1b30',30),('natural6',6)]:
        name=f'sp{speaker}_{group}'
        clips=sorted(Path('../p3c/out').glob(name+'_raw_*.wav'))
        assert len(clips)==nn
        rows=[]
        for p in clips:
            src=read(p)
            dst=through_pipe(src,configs['raw'])
            x=np.frombuffer(dst,dtype='<i2').astype(float)/32768
            l,tp=loud(dst)
            sl,stp=loud(src,22050)
            rows.append(dict(file=p.name,srclufs=sl,srctp=stp,lufs=l,tp=tp,peak=float(max(abs(x))),n=len(x),rails=int(np.sum(np.abs(x)>=32767/32768))))
        groups[name]=rows
        finite=[r['lufs'] for r in rows if np.isfinite(r['lufs'])]
        before=[r['srclufs'] for r in rows if np.isfinite(r['srclufs'])]
        print(name, 'n',len(rows), 'finite',len(finite),'median input LUFS',np.median(before),'median out LUFS',np.median(finite),'min/max finite',min(finite),max(finite),'input TP max',max(r['srctp'] for r in rows),'output TP max',max(r['tp'] for r in rows),'peak',max(r['peak'] for r in rows),'rail hits',sum(r['rails'] for r in rows),flush=True)
        Path('corpus.json').write_text(json.dumps(groups,indent=2).replace('-Infinity','null'))
