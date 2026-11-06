#!/usr/bin/env python3
"""Rule check for the J7 band. The band and shield-side area come from the board's own keepouts. Exact geometry: tracks by width,
vias by diameter, pads by rectangle. Every copper item in the band must be a named exception. Lists parts on the shield side.
Usage: audit_j7_band.py <board>; exit 1 on an unnamed item."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C,geo
OX=OY=50
EXC={ # net: why it may cross, its return path, and the clearance rule for it
 "3V3":"J7 LED anode feed. Return via the LED cathode track beside it; 0.5 mm to shield copper",
 "/ethernet/J7_YEL":"LED cathode to R1007, shield side. Return path is the 3V3 feed beside it; 0.5 mm to shield copper",
 "/ethernet/J7_ORN":"LED cathode to its resistor. Return path is the 3V3 feed beside it; 0.5 mm to shield copper",
 "/ethernet/J7_GRN":"LED cathode to its resistor. Return path is the 3V3 feed beside it; 0.5 mm to shield copper",
 "/ethernet/CHASSIS":"Shield net itself"}
PADS={("C1026","1"),("C1026","2"),("R1008","1"),("R1008","2")}  # the intended bridge parts
SHIELD_PARTS={"J7":"the jack","R1007":"LED resistor kept near J7 (review decision, shield-side component, not a band pad)"}
t=geo.parse(open(sys.argv[1]).read()); get=geo.get; un=geo.un
def poly(name):
    for n in t[1:]:
        if isinstance(n,list) and n and n[0]=="zone" and get(n,"name") and un(get(n,"name")[1])==name:
            return [(float(p[1])-OX,float(p[2])-OY) for p in get(get(n,"polygon"),"pts")[1:] if p[0]=="xy"]
    sys.exit("keepout not found: "+name)
def mk(P): return dict(pts=P,bb=(min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)))
B=mk(poly("J7 chassis barrier 2 mm")); A=mk(poly("J7 chassis area"))
edge=lambda Z:[(Z["pts"][i],Z["pts"][(i+1)%len(Z["pts"])]) for i in range(len(Z["pts"]))]
def cross(a,b,c,d):
    o=lambda p,q,r:(q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a,b,c)*o(a,b,d)<0 and o(c,d,a)*o(c,d,b)<0
def seg_dist(Z,a,b):
    if C.inpoly(a,Z) or C.inpoly(b,Z): return 0.0
    m=9e9
    for c,d in edge(Z):
        if cross(a,b,c,d): return 0.0
        m=min(m,C.d_ps(a,c,d),C.d_ps(b,c,d),C.d_ps(c,a,b),C.d_ps(d,a,b))
    return m
def rect_edges(p):
    x,y,h,w=p["x"],p["y"],p["sx"]/2,p["sy"]/2; q=[(x-h,y-w),(x+h,y-w),(x+h,y+w),(x-h,y+w)]; return [(q[i],q[(i+1)%4]) for i in range(4)]
seg,via,_=C.load(sys.argv[1]); bad=named=0
for s in seg:
    if seg_dist(B,s["a"],s["b"])<=s["w"]/2:
        ok=s["net"] in EXC; named+=ok; bad+=not ok; print("named  " if ok else "UNNAMED","track",s["net"],s["l"],s["a"],s["b"],EXC.get(s["net"],""))
for v in via:
    if seg_dist(B,v["p"],v["p"])<=v["r"]:
        ok=v["net"] in EXC; named+=ok; bad+=not ok; print("named  " if ok else "UNNAMED","via",v["net"],v["p"],EXC.get(v["net"],""))
g=geo.load(sys.argv[1]); pads=0
for r,c in g.items():
    for p in c["pads"]:
        if not p["net"]: continue
        h=any(seg_dist(B,a,b)==0 for a,b in rect_edges(p)) or (min(seg_dist(B,a,b) for a,b in rect_edges(p))==0)
        if h:
            pads+=1; ok=(r,p["n"]) in PADS or p["net"] in EXC; bad+=not ok
            print("named  " if ok else "UNNAMED","pad",r,p["n"],p["net"])
print("Shield-side area, parts with a pad inside:")
for r,c in g.items():
    if any(C.inpoly((p["x"],p["y"]),A) for p in c["pads"]) and not (r,c["pads"][0]["n"]) in PADS and not r.startswith(("C1026","R1008")):
        ok=r in SHIELD_PARTS; bad+=not ok
        gap=min(seg_dist(B,a,b) for p in c["pads"] for a,b in rect_edges(p))
        cy=c["bb"]; cgap=min(seg_dist(B,(cy[i],cy[j]),(cy[k],cy[l])) for i,j,k,l in ((0,1,2,1),(2,1,2,3),(2,3,0,3),(0,3,0,1))) if cy else None
        print("  ","named  " if ok else "UNNAMED",r,"pad to band",round(gap,2),"courtyard to band",round(cgap,2) if cgap is not None else "-",SHIELD_PARTS.get(r,""))
print(f"checked {len(seg)} tracks, {len(via)} vias, {sum(len(c['pads']) for c in g.values())} pads; band crossings named {named}, unnamed {bad}, pads in band {pads}"); sys.exit(1 if bad else 0)
