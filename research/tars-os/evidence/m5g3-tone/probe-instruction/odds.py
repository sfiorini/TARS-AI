"""Resampled chance of the emotion gates for i7: main and top-up prompts drawn separately; the top-up counts for emotions under 12, as in the scorer. Run beside final.py."""
import contextlib,io
s=open("final.py").read(); s=s[:s.index('for r in rows:\n    if r[0]=="i7"')]
with contextlib.redirect_stdout(io.StringIO()): exec(s)
A=[r for r in rows if r[0]=="i7"]; M=[r for r in A if r[1][0]=="m"]; T=[r for r in A if r[1][0]=="t"]
print("agreed curious: main",sum(r[3]=="curious" for r in M),"top-up",sum(r[3]=="curious" for r in T))
def sc(Mx,Tx):
    X=[r for r in Mx if r[3]]; Y=[r for r in Tx if r[3]]; ps=[];pr=0
    need={e for e in E if sum(r[3]==e for r in X)<12}
    for e in E:
        z=X+(Y if e in need else []); t=sum(r[3]==e for r in z);p=sum(r[2]==e for r in z);h=sum(r[2]==e==r[3] for r in z)
        if t>=12: ps.append(h/p if p else 0); pr+= h/t>=.6
    n=[r for r in X if r[3]=="neutral"]; return pr>=5, sum(ps)/len(ps)>=.8, sum(r[2]!="neutral" for r in n)/len(n)<=.1
g=random.Random(9)
for nt in(30,40):
    S=[sc(g.choices(M,k=len(M)),g.choices(T,k=nt)) for _ in range(4000)]
    print("top-up of",nt,"| five proven",sum(a for a,b,c in S)/4000,"| macro and FP",sum(b and c for a,b,c in S)/4000,"| all three",sum(a and b and c for a,b,c in S)/4000)
