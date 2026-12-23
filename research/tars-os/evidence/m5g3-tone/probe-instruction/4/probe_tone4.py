"""Probe 3 of instruction wordings on attempt 1 prompts, in the mix of the main set plus curious top-up. usage: dir part"""
import asyncio,sys,json,random
sys.path.insert(0,"scripts")
import tarsos.emotion as em, m5g3_harness as h
from pathlib import Path
A="Required for every reply: first one hidden tone tag, then the speech. The tag is one of [tone:neutral] [tone:happy] [tone:sad] [tone:excited] [tone:curious] [tone:concerned] [tone:amused]; never invent another. "
Z=" The tag is removed before anyone sees it, so earlier replies show none. Never mention it."
C={"i6":A+"It names your own tone, not the topic. An answer or advice is neutral, also about something odd. A reply carried by a joke or irony is amused, even about good news or a mystery. Asking for more of their story is curious. Gladness or praise is happy, sympathy or regret sad, high energy excited. Worry about safety or health, or a wellbeing check, is concerned, even with a joke. If unclear, neutral."+Z,
"i7":A+"It names your own tone, not the topic. An answer, advice or unclear reply is neutral, even with a light joke or odd topic. A reply carried by a joke or irony is amused, even about good news or a mystery. Asking for more of a story is curious. Gladness or praise is happy, sympathy or regret sad, high energy excited. Worry about safety or health or a wellbeing check is concerned, even with a joke."+Z}
if __name__=="__main__":
    for k,v in C.items(): print(k,len(v))
    assert all(len(v)<=700 for v in C.values())
    if len(sys.argv)<2: sys.exit()
    d=Path(sys.argv[1]); part=int(sys.argv[2])
    P={p.id:p for f in("prompts.jsonl","topup.jsonl") for p in h.load_prompts(d/f)}
    aims={}
    for f in("aims.jsonl","topup_aims.jsonl"):
        for l in open(d/f): x=json.loads(l); aims[x["id"]]=x["aim"]
    rnd=random.Random(31)
    m=sorted(i for i in aims if i[0]=="m" and P[i].kind=="plain"); allm=sorted(i for i in aims if i[0]=="m"); t=sorted(i for i in aims if i[0]=="t" and aims[i]=="curious")
    old=rnd.sample(m,125)+rnd.sample(t,30); jobs=[(i,["i7"]) for i in old]+[(i,["i6","i7"]) for i in allm if i not in old]; rnd.shuffle(jobs); jobs=jobs[part::2]; rnd=random.Random(300+part)
    async def main():
        r=h.TurnRunner(timeout_s=60,voice_matching=False)
        with open(d/f"four{part}.jsonl","x") as out:
            for i,ks in jobs:
                rnd.shuffle(ks)
                for k in ks:
                    em.TONE_TAG_INSTRUCTION=C[k]
                    x=await r.run_prompt(P[i],tone_tags=True)
                    out.write(json.dumps({"k":k,"id":i,"user":P[i].text,"label":x["label"],"wf":x["well_formed"],"spoken":x["spoken"],"model":x["answering_model"],"kind":P[i].kind})+"\n"); out.flush()
        print("done",len(jobs))
    asyncio.run(main())
