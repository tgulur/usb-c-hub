#!/usr/bin/env python3
"""Compares two boards item by item: footprints, tracks, vias, zone outlines and zone settings.
Usage: compare_boards.py <a.kicad_pcb> <b.kicad_pcb>; exit 1 on a difference."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
def items(path):
    t=geo.parse(open(path).read()); un=geo.un; get=geo.get; s=dict(fp=set(),seg=set(),via=set(),zone=set())
    r3=lambda v:round(float(v),3)
    nets={n[1]:un(n[2]) for n in t[1:] if isinstance(n,list) and n and n[0]=="net" and len(n)>2}
    nn=lambda x:(lambda v:"" if not v else (nets.get(v[1],un(v[1])) if str(v[1]).isdigit() else un(v[1])))(get(x,"net"))
    for n in t[1:]:
        if not isinstance(n,list) or not n: continue
        if n[0]=="footprint" and get(n,"transform"):
            T=get(n,"transform"); a=get(T,"translate"); ref=next(un(p[2]) for p in n if isinstance(p,list) and p[0]=="property" and un(p[1])=="Reference")
            s["fp"].add((ref,r3(a[1]),r3(a[2]),r3(get(T,"rotate")[1])))
        elif n[0]=="segment":
            A,B=get(n,"start"),get(n,"end"); s["seg"].add((nn(n),un(get(n,"layer")[1]),r3(A[1]),r3(A[2]),r3(B[1]),r3(B[2]),r3(get(n,"width")[1])))
        elif n[0]=="via":
            A=get(n,"at"); s["via"].add((nn(n),r3(A[1]),r3(A[2]),r3(get(n,"size")[1]),r3(get(n,"drill")[1])))
        elif n[0]=="zone":
            name=get(n,"name"); pts=[(r3(p[1]),r3(p[2])) for p in get(get(n,"polygon"),"pts")[1:] if p[0]=="xy"]
            lay=get(n,"layer") or get(n,"layers"); pr=get(n,"priority"); cp=get(n,"connect_pads"); keep=get(n,"keepout")
            s["zone"].add((un(name[1]) if name else "",nn(n),tuple(un(x) for x in lay[1:]),pr[1] if pr else "0",str(cp),str(keep),tuple(pts)))
    return s
a,b=items(sys.argv[1]),items(sys.argv[2]); bad=0
for k in a:
    print(f"{k}: {len(a[k])} vs {len(b[k])}, only first {len(a[k]-b[k])}, only second {len(b[k]-a[k])}")
    for x in sorted(a[k]-b[k],key=str)[:30]: print("  -",str(x)[:140]); bad+=1
    for x in sorted(b[k]-a[k],key=str)[:30]: print("  +",str(x)[:140]); bad+=1
sys.exit(1 if bad else 0)
