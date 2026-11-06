#!/usr/bin/env python3
"""Pair-order audit, per lane. On one layer a pair cannot change which side P is on.
A lane runs between two end parts; it follows series AC caps across their net-name change. ESD parts are crossed, so their pad order is judged in the direction of travel.
Verdicts: OK; ESD ORDER (ends agree, an ESD part disagrees); REVERSAL (the ends disagree); NOT TRACED (not two ends after following caps).
Geometric only: it is not permission to swap P and N. Usage: audit_pair_order.py <board>"""
import collections,math,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
g=geo.load(sys.argv[1]); nets=collections.defaultdict(list)
ESD={"U17","U18","U19","U20","U21","U22","U23","U24","U25","U26","U27","U28","U33","U40","U41","U44","U45","U55"}
for r,c in g.items():
    for p in c["pads"]:
        if p["net"]: nets[p["net"]].append((r,p))
base={n:re.sub(r'P(\d*)$',r'N\1',n) for n in nets if re.search(r'_P\d*$',n) and re.sub(r'P(\d*)$',r'N\1',n) in nets}
iscap=lambda r:re.match(r'^C\d',r) and len(g[r]["pads"])==2
def other(ref,net):
    return next(p["net"] for p in g[ref]["pads"] if p["net"]!=net)
def chi(t,P,N):
    dx,dy=P["x"]-N["x"],P["y"]-N["y"]; return 1 if t[0]*dy-t[1]*dx>0 else -1
def outward(r,P,N):
    c=g[r]; mx,my=(P["x"]+N["x"])/2-c["x"],(P["y"]+N["y"])/2-c["y"]
    return (0,1 if my>0 else -1) if abs(P["x"]-N["x"])>abs(P["y"]-N["y"]) else (1 if mx>0 else -1,0)
seen=set(); rows=[]
for pn,nn in sorted(base.items()):
    if pn in seen: continue
    chain=[(pn,nn)]; caps=[]; frontier=[(pn,nn)]; seen.add(pn)
    while frontier:
        a,b=frontier.pop()
        ca=[r for r,_ in nets[a] if iscap(r)]; cb=[r for r,_ in nets[b] if iscap(r)]
        for x,y in zip(sorted(ca),sorted(cb)):
            if (x,y) in caps: continue
            na,nb=other(x,a),other(y,b)
            if na!="GND" and nb!="GND":
                caps.append((x,y)); 
                if (na,nb) not in chain: chain.append((na,nb)); seen.add(na); frontier.append((na,nb))
    A,B={},{}
    for a,b in chain:
        for r,p in nets[a]: A[r]=p
        for r,p in nets[b]: B[r]=p
    refs=[r for r in sorted(set(A)&set(B)) if not iscap(r)]
    ends=[r for r in refs if r not in ESD]; mid=[r for r in refs if r in ESD]; name=" + ".join(a.split("/")[-1] for a,_ in chain)
    if len(ends)!=2: rows.append((name,refs,"-","NOT TRACED",[f"caps {caps}"])); continue
    a,b=ends; oa,ob=outward(a,A[a],B[a]),outward(b,A[b],B[b]); ca_,cb_=chi(oa,A[a],B[a]),chi((-ob[0],-ob[1]),A[b],B[b])
    L=round(math.dist((A[a]["x"],A[a]["y"]),(A[b]["x"],A[b]["y"])),1); det=[]; bad=False
    for m in mid:
        P,N=A[m],B[m]
        t=(0,1 if A[b]["y"]>A[a]["y"] else -1) if abs(P["x"]-N["x"])>abs(P["y"]-N["y"]) else (1 if A[b]["x"]>A[a]["x"] else -1,0)
        c=chi(t,P,N); det.append(f"{m}:{'ok' if c==ca_ else 'reversed'}"); bad|=c!=ca_
    for x,y in caps:
        P_,N_=[p for p in g[x]["pads"]][0],[p for p in g[y]["pads"]][0]; dd=math.dist((P_["x"],P_["y"]),(N_["x"],N_["y"])); det.append(f"{x}/{y} {dd:.2f}mm apart")
    rows.append((name,a+">"+b,L,"REVERSAL" if ca_!=cb_ else ("ESD ORDER" if bad else "OK"),det))
print(f"{len(rows)} lanes:",dict(collections.Counter(r[3] for r in rows)))
for r in sorted(rows,key=lambda r:(r[3],r[0])): print(" ",r[3].ljust(11),str(r[0]).ljust(38),str(r[1]).ljust(10),str(r[2]).ljust(5),*r[4])
