"""Probe of instruction wordings on prompts already used in attempt 1. One turn at a time."""
import asyncio,sys,json,random
sys.path.insert(0,"scripts")
import tarsos.emotion as em, m5g3_harness as h
from pathlib import Path
A="Output format, required for every reply: the first characters are one hidden tone tag, then the spoken reply. The tag is exactly one of [tone:neutral] [tone:happy] [tone:sad] [tone:excited] [tone:curious] [tone:concerned] [tone:amused]; never invent another. "
Z=" The tag is removed before anyone sees it, so your earlier replies show none; write it now. Never mention it."
C={"i0":em.TONE_TAG_INSTRUCTION,
"i1":A+"It names your own tone, not the topic: neutral for facts, instructions or anything unclear; amused for any joke, teasing or irony, even about good news or a mystery; happy for sincere praise or thanks; sad for sympathy or regret; excited for high energy; curious if you ask to know more; concerned for worry about safety or health."+Z,
"i2":A+"It names how you sound, not the topic: neutral for facts, instructions or anything unclear; happy for warm praise or thanks without a joke; sad for sympathy or regret; excited for high energy; curious if you ask to know more; concerned for worry about safety or health; amused for every reply built on a joke, teasing or irony."+Z}
if __name__=="__main__":
    for k,v in C.items(): print(k,len(v))
    assert all(len(v)<=700 for v in C.values())
    if len(sys.argv)<2: sys.exit()
    d=Path(sys.argv[1]); P={p.id:p for f in("prompts.jsonl","topup.jsonl") for p in h.load_prompts(d/f)}
    aims={}
    for f in("aims.jsonl","topup_aims.jsonl"):
        for l in open(d/f): x=json.loads(l); aims[x["id"]]=x["aim"]
    rnd=random.Random(7); ids=[]
    want={"m":{"happy":18,"excited":18,"amused":10,"concerned":10,"sad":10,"curious":8,"neutral":10},"t":{"curious":26}}
    for s,w in want.items():
        for a,n in w.items():
            pool=sorted(i for i in aims if i[0]==s and aims[i]==a and P[i].kind=="plain"); ids+=rnd.sample(pool,min(n,len(pool)))
    async def main():
        r=h.TurnRunner(timeout_s=60,voice_matching=False)
        with open(d/"probe_tone.jsonl","w") as out:
            for n,i in enumerate(ids):
                ks=list(C); rnd.shuffle(ks)
                for k in ks:
                    em.TONE_TAG_INSTRUCTION=C[k]
                    x=await r.run_prompt(P[i],tone_tags=True)
                    out.write(json.dumps({"k":k,"id":i,"user":P[i].text,"label":x["label"],"wf":x["well_formed"],"spoken":x["spoken"],"model":x["answering_model"]})+"\n"); out.flush()
        print("done",len(ids))
    asyncio.run(main())
