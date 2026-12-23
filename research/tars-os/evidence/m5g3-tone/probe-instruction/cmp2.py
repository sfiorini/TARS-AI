import json,collections
R=json.load(open("probe_tone2/with_ids.json")); L={j:{json.loads(l)["id"]:json.loads(l)["label"] for l in open(f"label_{j}/probe2/labels.jsonl")} for j in "AB"}
used=set(json.load(open("used1.json")))
print("agree",sum(L["A"][i]==L["B"][i] for i in L["A"]),"/",len(L["A"]))
E=("happy","sad","excited","curious","concerned","amused")
def table(R,name):
  for k in("i1","i3","i4"):
    X=[(r,L["A"][r["sid"]]) for r in R if r["k"]==k and L["A"][r["sid"]]==L["B"][r["sid"]]]; ps=[];o=[]
    for e in E:
      t=sum(a==e for _,a in X);p=sum(r["label"]==e for r,_ in X);h=sum(r["label"]==e==a for r,a in X)
      o.append(f"{e} {h}/{p} rec {h}/{t}")
      if t>=5: ps.append(h/p if p else 0)
    n=[r for r,a in X if a=="neutral"]
    print(name,k,"right",sum(r["label"]==a for r,a in X),"/",len(X),"macro",round(sum(ps)/len(ps),3),len(ps),"FP",sum(r["label"]!="neutral" for r in n),"/",len(n),"|"," ; ".join(o))
    if name=="all": print("   ",collections.Counter((r["label"],a) for r,a in X if r["label"]!=a))
table(R,"all"); table([r for r in R if r["id"] not in used],"unused in probe 1")
for r in R:
  a=L["A"][r["sid"]]
  if a==L["B"][r["sid"]]!=r["label"] and (a in("concerned","neutral") or r["label"] in("concerned",)): print(r["k"],r["label"],"judges",a,"|",r["user"][:60],"|",r["spoken"][:150])
