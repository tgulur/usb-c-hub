#!/usr/bin/env python3
"""Pair-order audit, per lane. A pair cannot change which side P is on while staying on one layer.
A lane runs from its first end part to its last. ESD parts sit in the middle and are crossed, so their pad order is judged in the direction of travel.
Verdicts: OK; ESD ORDER (the ends agree, an ESD part disagrees: a rotation or channel choice can fix it); REVERSAL (the two ends disagree).
Parts that sit on the far side of AC caps are separate lanes. Usage: audit_pair_order.py <board>"""
import collections,math,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
g=geo.load(sys.argv[1]); nets=collections.defaultdict(list)
ESD=set(sys.argv[2].split(",")) if len(sys.argv)>2 else {"U17","U18","U19","U20","U21","U22","U23","U24","U25","U26","U27","U28","U33","U40","U41","U44","U45","U55"}
for r,c in g.items():
    for p in c["pads"]:
        if p["net"]: nets[p["net"]].append((r,p))
pairs={n:re.sub(r'P(\d*)$',r'N\1',n) for n in nets if re.search(r'_P\d*$',n) and re.sub(r'P(\d*)$',r'N\1',n) in nets}
def chi(travel,P,N):
    dx,dy=P["x"]-N["x"],P["y"]-N["y"]; return 1 if travel[0]*dy-travel[1]*dx>0 else -1
def outward(r,P,N):
    c=g[r]; mx,my=(P["x"]+N["x"])/2-c["x"],(P["y"]+N["y"])/2-c["y"]
    return (0,1 if my>0 else -1) if abs(P["x"]-N["x"])>abs(P["y"]-N["y"]) else (1 if mx>0 else -1,0)
rows=[]
for pn,nn in sorted(pairs.items()):
    A={r:p for r,p in nets[pn]}; B={r:p for r,p in nets[nn]}; refs=sorted(set(A)&set(B))
    if len(refs)<2: continue
    ends=[r for r in refs if r not in ESD]; mid=[r for r in refs if r in ESD]
    if len(ends)!=2:
        rows.append((pn.split("/")[-1],refs,"-","NOT A TWO-END LANE",[]));continue
    a,b=ends; oa=outward(a,A[a],B[a]); ob=outward(b,A[b],B[b]); ca=chi(oa,A[a],B[a]); cb=chi((-ob[0],-ob[1]),A[b],B[b])
    L=math.dist((A[a]["x"],A[a]["y"]),(A[b]["x"],A[b]["y"])); det=[]
    bad=False
    for m in mid:
        P,N=A[m],B[m]
        if abs(P["x"]-N["x"])>abs(P["y"]-N["y"]): t=(0,1 if A[b]["y"]>A[a]["y"] else -1)
        else: t=(1 if A[b]["x"]>A[a]["x"] else -1,0)
        c=chi(t,P,N); det.append(f"{m}:{'ok' if c==ca else 'reversed'}"); bad|=c!=ca
    v="REVERSAL" if ca!=cb else ("ESD ORDER" if bad else "OK")
    rows.append((pn.split("/")[-1],a+">"+b,round(L,1),v,det))
print(f"{len(rows)} lanes:",dict(collections.Counter(r[3] for r in rows)))
for r in sorted(rows,key=lambda r:(r[3],r[0])): print(" ",r[3].ljust(18),r[0].ljust(20),str(r[1]).ljust(12),r[2],*r[4])
