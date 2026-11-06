#!/usr/bin/env python3
"""U10 block checks that DRC cannot make: single AGND tie, Kelvin isolation, sense vias clear of same-net pours, via-in-pad list.
Usage: check_u10_block.py <board>; exit 1 on a failure."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C
B=sys.argv[1]; bad=0
def ok(c,msg):
    global bad; print(("PASS " if c else "FAIL ")+msg); bad+=0 if c else 1
seg,via,fill=C.load(B); orig=C.load
near=lambda v,p:math.dist(v["p"],p)<.01
def groups(drop_via=(),drop_pads=(),net="GND"):
    def L(path):
        s,v,f=orig(path); return s,[x for x in v if not (x["net"]==net and any(near(x,p) for p in drop_via))],f
    C.load=L; res,g=C.analyse(B); C.load=orig
    return res[net][0]
AG={"U10.10","C323.2","C324.2","R308.2","R307.2","R303.2","R305.2","C322.2","R306.2","C306.2"}
PG={"U10.9","U10.24","Q4.1","Q4.2","Q4.3","C301.2","C305.2","C325.2","C309.2","C312.2"}
tag=lambda g:{f'{p["ref"]}.{p["n"]}' for p in g}
gs=groups()
main=next(tag(g) for g in gs if "U10.24" in tag(g))
ok(AG<=main and PG<=main,"AGND and PGND sets are all joined with star via in place")
gs=groups(drop_via=[(18.58,43.3)])
ag=[g for g in gs if tag(g)&AG]; pg=[g for g in gs if tag(g)&PG]
ok(all(not tag(g)&PG for g in ag) and set().union(*[tag(g) for g in ag])>=AG,f"without the star via, AGND splits from PGND ({len(ag)} islands, no PGND pad in any): the C306 via is its only tie")
for g in ag: print("     island:",sorted(tag(g)))
PTS={"RP":((26.7,42.9),"/power_rails/PORT_RAW"),"ISPV":((24.2,46.9),"/power_rails/PORT_RAW"),"RN":((30.7,43.35),"5V_PORT"),"ISNV":((24.3,45.95),"5V_PORT")}
for n,(p,net) in PTS.items():
    r=.225; hits=[]
    for z in fill:
        if z["net"]!=net: continue
        pts=z["pts"]; d=min(C.d_ps(p,pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts)))
        if C.inpoly(p,z) or d<=r: hits.append(z["l"])
    ok(not hits,f"sense via {n} {p} touches no {net.split('/')[-1]} pour on any layer {hits or ''}")
    if any(near(dict(p=p),q) for q in [p]) and not any(math.dist(v["p"],p)<.01 for v in via): ok(False,f"sense via {n} missing")
sense=[s for s in seg if s["w"]==.15 and s["net"] in("/power_rails/PORT_RAW","5V_PORT")]
for s in sense:
    for z in fill:
        if z["net"]==s["net"] and z["l"]==s["l"]:
            bad_end=[e for e in (s["a"],s["b"]) if C.inpoly(e,z)]
            if bad_end: ok(False,f"sense track end {bad_end} lies in pour {z['l']}")
print(f"     {len(sense)} sense segments checked against same-net pours")
L=lambda net,l=None:sum(math.dist(s['a'],s['b']) for s in seg if s['net'].endswith(net) and (l is None or s['l']==l))
print(f"     lengths: ISP L3 {L('PORT_RAW','In2.Cu'):.2f} mm, ISN L3 {L('5V_PORT','In2.Cu'):.2f} mm, INA_P {L('INA_P'):.2f}, INA_N {L('INA_N'):.2f}, Q3_G {L('Q3_G'):.1f}, Q4_G {L('Q4_G'):.1f}")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
u=geo.load(B)["U10"]; vip=[]
for p in u["pads"]:
    if p["n"] in("24","26"):
        for v in via:
            if v["net"]==p["net"] and C.d_pr(v["p"],(p["x"],p["y"]),p["sx"]/2,p["sy"]/2)==0: vip.append((p["n"],p["net"].split("/")[-1],round(v["p"][0],3),round(v["p"][1],3)))
print("     via-in-pad:",vip); ok(len(vip)==4,"four U10 bar via-in-pad holes found")
print("failures",bad); sys.exit(1 if bad else 0)
