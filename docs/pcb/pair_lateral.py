#!/usr/bin/env python3
"""Lateral clearance from a routed pair to same-layer copper on GND and on other nets: tracks, pads and pours, edge to edge.
Usage: pair_lateral.py <board> <P net> <N net> [layer]"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C,geo
B,PN,NN=sys.argv[1:4]; L=sys.argv[4] if len(sys.argv)>4 else "F.Cu"
seg,via,fill=C.load(B); g=geo.load(B); side="F" if L=="F.Cu" else "B"; rows=[]
S=[s for s in seg if s["net"] in(PN,NN) and s["l"]==L]
pts=[]
for s in S:
    n=max(int(math.dist(s["a"],s["b"])/.05),1)
    pts+=[(s["a"][0]+(s["b"][0]-s["a"][0])*i/n,s["a"][1]+(s["b"][1]-s["a"][1])*i/n,s["w"]/2,s["net"]) for i in range(n+1)]
best={}
def upd(k,d,q,w):
    if k not in best or d<best[k][0]: best[k]=(d,q,w)
for q in pts:
    p=q[:2]
    for r,c in g.items():
        if c["side"]!=side: continue
        for a in c["pads"]:
            if a["net"] in(PN,NN) or not a["n"]: continue
            if abs(a["x"]-p[0])>4 or abs(a["y"]-p[1])>4: continue
            d=C.d_pr(p,(a["x"],a["y"]),a["sx"]/2,a["sy"]/2)-q[2]
            upd(("GND" if a["net"]=="GND" else "other","pad"),d,p,f'{r}.{a["n"]} {a["net"].split("/")[-1][:14]}')
    for t in seg:
        if t["l"]==L and t["net"] not in(PN,NN):
            d=C.d_ps(p,t["a"],t["b"])-t["w"]/2-q[2]; upd(("GND" if t["net"]=="GND" else "other","track"),d,p,t["net"].split("/")[-1][:14])
    for v in via:
        if v["net"] not in (PN,NN):
            d=math.dist(p,v["p"])-v["r"]-q[2]; upd(("GND" if v["net"]=="GND" else "other","via"),d,p,v["net"].split("/")[-1][:14])
    for z in fill:
        if z["l"]==L and z["net"] not in (PN,NN):
            b=z["bb"]
            if p[0]<b[0]-4 or p[0]>b[2]+4 or p[1]<b[1]-4 or p[1]>b[3]+4: continue
            P=z["pts"]; d=min(C.d_ps(p,P[i],P[(i+1)%len(P)]) for i in range(0,len(P)))-q[2]; upd(("GND" if z["net"]=="GND" else "other","pour"),d,p,z["net"].split("/")[-1][:14])
for k,v in sorted(best.items(),key=lambda kv:kv[1][0]): print(k,round(v[0],3),"mm at",tuple(round(x,2) for x in v[1]),v[2])
print("pours on this layer within 4 mm:",any(k[1]=="pour" for k in best))
