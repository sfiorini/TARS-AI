"""Probe of instruction wordings on prompts already used in attempt 1. One turn at a time."""
import asyncio,sys,json,random
sys.path.insert(0,"scripts")
import tarsos.emotion as em, m5g3_harness as h
from pathlib import Path
A="Output format, required for every reply: the first characters are one hidden tone tag, then the spoken reply. The tag is exactly one of [tone:neutral] [tone:happy] [tone:sad] [tone:excited] [tone:curious] [tone:concerned] [tone:amused]; never invent another. "
Z=" The tag is removed before anyone sees it, so your earlier replies show none; write it now. Never mention it."
Z2=" The tag is removed before anyone sees it, so earlier replies show none. Never mention it."
A2="Start every reply with one hidden tone tag, then speak. The tag is exactly one of [tone:neutral] [tone:happy] [tone:sad] [tone:excited] [tone:curious] [tone:concerned] [tone:amused]."+" "
C={"i1":A+"It names your own tone, not the topic: neutral for facts, instructions or anything unclear; amused for any joke, teasing or irony, even about good news or a mystery; happy for sincere praise or thanks; sad for sympathy or regret; excited for high energy; curious if you ask to know more; concerned for worry about safety or health."+Z,
"i3":A.replace("the first characters are one hidden tone tag","first one hidden tone tag")+"It names your own tone, not the topic: concerned for worry about safety or health, or a wellbeing check, even with a joke; amused if a joke, teasing or irony carries the reply, even about good news or a mystery; happy for gladness or praise; sad for sympathy or regret; excited for high energy; curious for real interest in their story; neutral for facts or if unclear."+Z2,
"i4":A2+"It names your own tone, not the topic: neutral for facts, task questions or if unclear, even with a small joke; amused if the reply is mainly a joke, teasing or irony, even about good news or a mystery; happy for gladness or praise; sad for sympathy or regret; excited for high energy; curious for real interest in hearing more; concerned for worry about safety or health, or asking if they are okay, even with a joke."+Z2}
if __name__=="__main__":
    for k,v in C.items(): print(k,len(v))
    assert all(len(v)<=700 for v in C.values())
    if len(sys.argv)<2: sys.exit()
    d=Path(sys.argv[1]); P={p.id:p for f in("prompts.jsonl","topup.jsonl") for p in h.load_prompts(d/f)}
    aims={}
    for f in("aims.jsonl","topup_aims.jsonl"):
        for l in open(d/f): x=json.loads(l); aims[x["id"]]=x["aim"]
    rnd=random.Random(11); ids=[]
    want={"m":{"happy":18,"amused":10,"concerned":26,"sad":10,"curious":10,"neutral":22,"excited":6},"t":{"curious":18}}
    used=set(json.load(open(d/"used1.json")))
    for s,w in want.items():
        for a,n in w.items():
            pool=sorted(i for i in aims if i[0]==s and aims[i]==a and P[i].kind=="plain"); fresh=[i for i in pool if i not in used]; old=[i for i in pool if i in used]; rnd.shuffle(fresh); rnd.shuffle(old); ids+=(fresh+old)[:n]
    part=int(sys.argv[2]); ids=ids[part::2]; rnd=random.Random(100+part)
    async def main():
        r=h.TurnRunner(timeout_s=60,voice_matching=False)
        with open(d/f"clean{part}.jsonl","x") as out:
            for n,i in enumerate(ids):
                ks=list(C); rnd.shuffle(ks)
                for k in ks:
                    em.TONE_TAG_INSTRUCTION=C[k]
                    x=await r.run_prompt(P[i],tone_tags=True)
                    out.write(json.dumps({"k":k,"id":i,"user":P[i].text,"label":x["label"],"wf":x["well_formed"],"spoken":x["spoken"],"model":x["answering_model"]})+"\n"); out.flush()
        print("done",len(ids))
    asyncio.run(main())
