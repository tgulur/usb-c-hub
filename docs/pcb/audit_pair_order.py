#!/usr/bin/env python3
"""Pair-order audit: on one layer a diff pair cannot change which side P is on. For every pair of parts sharing a P/N pair it reports
whether P keeps its side on the way between the two pad pairs. "twist" means a layer swap or a net-level P/N change is needed.
Usage: audit_pair_order.py <board>"""
import collections,math,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
g=geo.load(sys.argv[1]); nets=collections.defaultdict(list)
for r,c in g.items():
    for p in c["pads"]:
        if p["net"]: nets[p["net"]].append((r,p))
pairs={}
for n in nets:
    m=re.match(r'(.*?)(_?)([PN])(\d*)$',n)
    if m and m.group(3)=="P":
        q=m.group(1)+m.group(2)+"N"+m.group(4)
        if q in nets: pairs[n]=q
def side(ref,P,N,direction):
    c=g[ref]; mx,my=(P["x"]+N["x"])/2,(P["y"]+N["y"])/2; ox,oy=mx-c["x"],my-c["y"]
    # pads run along one axis, so the pair leaves perpendicular to it
    dx,dy=P["x"]-N["x"],P["y"]-N["y"]
    if abs(dx)>abs(dy): ox,oy=0,(1 if oy>0 else -1)
    else: ox,oy=(1 if ox>0 else -1),0
    ox,oy=ox*direction,oy*direction
    return 1 if ox*dy-oy*dx>0 else -1
out=[]
for pn,nn in sorted(pairs.items()):
    A={r:p for r,p in nets[pn]}; B={r:p for r,p in nets[nn]}; refs=sorted(set(A)&set(B))
    for i,a in enumerate(refs):
        for b in refs[i+1:]:
            d=math.dist((A[a]["x"],A[a]["y"]),(A[b]["x"],A[b]["y"]))
            same=g[a]["side"]==g[b]["side"]
            s=side(a,A[a],B[a],1); t=side(b,A[b],B[b],-1)
            out.append((pn.split("/")[-1],a,b,round(d,1),"ok" if s==t else "twist",g[a]["side"]+g[b]["side"]))
out.sort(key=lambda v:(v[4],v[3]))
print(f"{len(pairs)} pairs, {len(out)} part-to-part spans; twist {sum(1 for v in out if v[4]=='twist')}, ok {sum(1 for v in out if v[4]=='ok')}")
for v in out: print(" ",v)
