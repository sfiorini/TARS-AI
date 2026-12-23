"""Full comparison on the whole attempt 1 main set plus 30 curious top-up prompts: i0 (attempt 1), i6, i7. Also 4000 resamples of prompts."""
import json,collections,random
rd=lambda p:{json.loads(l)["id"]:json.loads(l)["label"] for l in open(p)}
rows=[] # k,id,label,truth or None
for n in(3,4):
    a,b=rd(f"label_A/probe{n}/labels.jsonl"),rd(f"label_B/probe{n}/labels.jsonl"); print("probe",n,"agree",sum(a[i]==b[i] for i in a),"/",len(a))
    for r in json.load(open(f"probe_tone{n}/with_ids.json")): rows.append((r["k"],r["id"],r["label"],a[r["sid"]] if a[r["sid"]]==b[r["sid"]] else None,r["user"],r["spoken"]))
ids={r[1] for r in rows if r[0]=="i7"}
for res,mp,n in(("main.jsonl","main_map.json","main"),("topup_results.jsonl","topup_map.json","topup")):
    inv={v:k for k,v in json.load(open("tone1/"+mp))["entries"].items()}; a,b=rd(f"tone1/{n}_labels_A.jsonl"),rd(f"tone1/{n}_labels_B.jsonl")
    for l in open("tone1/"+res):
        x=json.loads(l); i=x.get("id")
        if i in ids and i in inv: rows.append(("i0",i,x["label"],a[inv[i]] if a[inv[i]]==b[inv[i]] else None,"",""))
E=("happy","sad","excited","curious","concerned","amused")
def score(X):
    ps=[];o=[];ok=0
    for e in E:
        s=[r for r in X if e=="curious" or r[1][0]=="m"]   # as in the scorer: top-up counts for the eligible tone only
        t=sum(r[3]==e for r in s);p=sum(r[2]==e for r in s);h=sum(r[2]==e==r[3] for r in s)
        o.append(f"{e} {h}/{p} rec {h}/{t}")
        if t>=12: ps.append(h/p if p else 0)
        ok+= t>=12 and h/t>=.6
    n=[r for r in X if r[3]=="neutral" and r[1][0]=="m"]; f=sum(r[2]!="neutral" for r in n)
    return sum(ps)/len(ps),f/len(n),f"{f}/{len(n)}",o,ok
for k in("i0","i6","i7"):
    A=[r for r in rows if r[0]==k]; X=[r for r in A if r[3]]
    m,fr,fs,o,ok=score(X); print(k,"prompts",len(A),"agreed",len(X),"right",sum(r[2]==r[3] for r in X),"macro",round(m,3),"FP",fs,round(fr,3),"proven",ok,"|"," ; ".join(o))
    print("   ",collections.Counter((r[2],r[3]) for r in X if r[2]!=r[3]).most_common(9))
    g=random.Random(5); S=[score(g.choices(X,k=len(X))) for _ in range(4000)]
    print("    resampled: macro>=.8",round(sum(s[0]>=.8 for s in S)/4000,2),"FP<=.1",round(sum(s[1]<=.1 for s in S)/4000,2),"both",round(sum(s[0]>=.8 and s[1]<=.1 for s in S)/4000,2))
for r in rows:
    if r[0]=="i7" and r[3] and r[2]!=r[3] and ("neutral" in r[2:4] or r[3]=="concerned"): print(r[2],"judges",r[3],"|",r[4][:60],"|",r[5][:140])
