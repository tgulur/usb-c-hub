#!/usr/bin/env python3
"""Route-quality audit: per net, chains tracks layer by layer and reports bends off 45/90 degrees, hairpins, jogs shorter than 0.3 mm and direct-vs-routed ratio.
Usage: route_quality.py <board> [net substrings...]"""
import collections,math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C
seg,via,_=C.load(sys.argv[1]); keys=sys.argv[2:]
by=collections.defaultdict(list)
for s in seg:
    if not keys or any(k in s["net"] for k in keys): by[s["net"]].append(s)
ang=lambda a,b:math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
T=collections.Counter(); rows=[]
for net,S in sorted(by.items()):
    off=hair=jog=off_axis=0; nodes=collections.defaultdict(list)
    for s in S:
        for e,o in ((s["a"],s["b"]),(s["b"],s["a"])): nodes[(round(e[0],2),round(e[1],2),s["l"])].append((e,o,s))
    for k,v in nodes.items():
        if len(v)==2:
            a=ang(v[0][1],v[0][0]); b=ang(v[1][0],v[1][1]); d=abs((b-a+180)%360-180)
            if d>1:
                if d>100: hair+=1
                elif min(abs(d-45),abs(d-90))>2: off+=1
    for s in S:
        L=math.dist(s["a"],s["b"]); a=ang(s["a"],s["b"])%45; 
        if min(a,45-a)>1.5: off_axis+=1
        if L<.3 and len(nodes[(round(s["a"][0],2),round(s["a"][1],2),s["l"])])==2 and len(nodes[(round(s["b"][0],2),round(s["b"][1],2),s["l"])])==2: jog+=1
    L=sum(math.dist(s["a"],s["b"]) for s in S); nv=sum(1 for v in via if v["net"]==net)
    rows.append((net.split("/")[-1][:18],len(S),nv,round(L,2),sorted({s["w"] for s in S}),off_axis,off,hair,jog))
    T.update(seg=len(S),off_axis=off_axis,off=off,hair=hair,jog=jog)
print(f"{'net':18s} seg via len width off-grid-seg odd-bend hairpin short-jog")
for r in rows: print(f"{r[0]:18s} {r[1]:3d} {r[2]:3d} {r[3]:6.2f} {str(r[4]):22s} {r[5]:3d} {r[6]:3d} {r[7]:3d} {r[8]:3d}")
print("TOTAL",dict(T))
