#!/usr/bin/env python3
"""Connectivity from the board's copper, independent of KiCad's unconnected list, which stops short of the real total.
Joins pads, tracks, vias and filled zones net by net. Zones must be filled in the saved board.
Usage: connectivity.py <board> [--stage] [--drc drc.json]"""
import collections,json,math,os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import geo
OX=OY=50
STAGE=re.compile(r'^(U10|Q3|Q4|L1|C30[1-9]|C31\d|C32[0-5]|R30[1-9]|R310|R34[01]|C350|U36)$')
def load(path):
    t=geo.parse(open(path).read()); un=geo.un; get=geo.get
    nets={n[1]:un(n[2]) for n in t[1:] if isinstance(n,list) and n and n[0]=="net" and len(n)>2}
    nn=lambda x:(lambda v:"" if not v else (nets.get(v[1],un(v[1])) if str(v[1]).isdigit() else un(v[1])))(get(x,"net"))
    seg,via,fill=[],[],[]
    for n in t[1:]:
        if not isinstance(n,list) or not n: continue
        if n[0]=="segment":
            a,b=get(n,"start"),get(n,"end"); seg.append(dict(net=nn(n),l=un(get(n,"layer")[1]),a=(float(a[1])-OX,float(a[2])-OY),b=(float(b[1])-OX,float(b[2])-OY),w=float(get(n,"width")[1])))
        elif n[0]=="via":
            a=get(n,"at"); via.append(dict(net=nn(n),p=(float(a[1])-OX,float(a[2])-OY),r=float(get(n,"size")[1])/2))
        elif n[0]=="zone" and not get(n,"keepout"):
            for f in n:
                if isinstance(f,list) and f[0]=="filled_polygon":
                    pts=[(float(p[1])-OX,float(p[2])-OY) for p in get(f,"pts")[1:] if p[0]=="xy"]
                    fill.append(dict(net=nn(n),l=un(get(f,"layer")[1]),pts=pts,bb=(min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts))))
    return seg,via,fill
def inpoly(p,z):
    x,y=p;b=z["bb"]
    if x<b[0] or x>b[2] or y<b[1] or y>b[3]: return False
    c=False;P=z["pts"];j=len(P)-1
    for i in range(len(P)):
        if (P[i][1]>y)!=(P[j][1]>y) and x<(P[j][0]-P[i][0])*(y-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: c=not c
        j=i
    return c
def d_ps(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy;u=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L));return math.hypot(p[0]-a[0]-u*dx,p[1]-a[1]-u*dy)
def d_ss(s,t):
    return min(d_ps(s["a"],t["a"],t["b"]),d_ps(s["b"],t["a"],t["b"]),d_ps(t["a"],s["a"],s["b"]),d_ps(t["b"],s["a"],s["b"]))
def d_pr(p,c,hx,hy): return math.hypot(max(abs(p[0]-c[0])-hx,0),max(abs(p[1]-c[1])-hy,0))
def analyse(path):
    g=geo.load(path); seg,via,fill=load(path)
    by=collections.defaultdict(lambda:dict(pads=[],seg=[],via=[],fill=[]))
    for r,c in g.items():
        for p in c["pads"]:
            if p["net"] and not p["net"].startswith("unconnected"):
                by[p["net"]]["pads"].append(dict(ref=r,n=p["n"],c=(p["x"],p["y"]),hx=p["sx"]/2,hy=p["sy"]/2,th=p.get("k") in("thru_hole",),l=("F.Cu" if c["side"]=="F" else "B.Cu")))
    for s in seg: by[s["net"]]["seg"].append(s)
    for v in via: by[v["net"]]["via"].append(v)
    for z in fill: by[z["net"]]["fill"].append(z)
    res={}
    for net,d in by.items():
        if not net: continue
        N=[("p",x) for x in d["pads"]]+[("s",x) for x in d["seg"]]+[("v",x) for x in d["via"]]+[("z",x) for x in d["fill"]]
        par=list(range(len(N)))
        def f(i):
            while par[i]!=i: par[i]=par[par[i]];i=par[i]
            return i
        def U(i,j): par[f(i)]=f(j)
        idx={"p":[],"s":[],"v":[],"z":[]}
        for i,(k,_) in enumerate(N): idx[k].append(i)
        on=lambda P,l:P["th"] or P["l"]==l
        for i in idx["s"]:
            s=N[i][1]
            for j in idx["s"]:
                if j>i and N[j][1]["l"]==s["l"] and d_ss(s,N[j][1])<=(s["w"]+N[j][1]["w"])/2: U(i,j)
            for j in idx["p"]:
                P=N[j][1]
                if on(P,s["l"]) and (min(d_pr(s["a"],P["c"],P["hx"],P["hy"]),d_pr(s["b"],P["c"],P["hx"],P["hy"]))<=s["w"]/2 or d_ps(P["c"],s["a"],s["b"])<=s["w"]/2): U(i,j)
            for j in idx["v"]:
                if min(d_ps(N[j][1]["p"],s["a"],s["b"]),9e9)<=N[j][1]["r"]+s["w"]/2: U(i,j)
            for j in idx["z"]:
                if N[j][1]["l"]==s["l"] and (inpoly(s["a"],N[j][1]) or inpoly(s["b"],N[j][1])): U(i,j)
        for i in idx["v"]:
            v=N[i][1]
            for j in idx["z"]:
                if inpoly(v["p"],N[j][1]): U(i,j)
            for j in idx["p"]:
                P=N[j][1]
                if d_pr(v["p"],P["c"],P["hx"],P["hy"])<=v["r"]: U(i,j)
            for j in idx["v"]:
                if j>i and math.dist(v["p"],N[j][1]["p"])<=v["r"]+N[j][1]["r"]: U(i,j)
        for i in idx["p"]:
            P=N[i][1]; c=P["c"]; sam=[(c[0]+P["hx"]*.98*u/2,c[1]+P["hy"]*.98*w/2) for u in (-2,-1,0,1,2) for w in (-2,-1,0,1,2)]
            for j in idx["z"]:
                if on(P,N[j][1]["l"]) and any(inpoly(q,N[j][1]) for q in sam): U(i,j)
            for j in idx["p"]:
                if j>i:
                    Q=N[j][1]
                    if P["ref"]==Q["ref"] and P["n"]==Q["n"]: U(i,j)
        gs=collections.defaultdict(list)
        for i,(k,x) in enumerate(N): gs[f(i)].append((k,x))
        gs=sorted(gs.values(),key=lambda g_:-sum(1 for k,_ in g_ if k=="p"))
        res[net]=[[x for k,x in g_ if k=="p"] for g_ in gs if any(k=="p" for k,_ in g_)], sum(1 for g_ in gs if not any(k=="p" for k,_ in g_)) and [[(k,x.get("p") or x.get("a") or x["bb"]) for k,x in g_] for g_ in gs if not any(k=="p" for k,_ in g_)]
    return res,g
if __name__=="__main__":
    res,g=analyse(sys.argv[1])
    missing=sum(max(len(v[0])-1,0) for v in res.values()); npads=sum(len(c["pads"]) for c in g.values())
    print(f"nets {len(res)}, pads {npads}, missing links {missing}, nets complete {sum(1 for v in res.values() if len(v[0])==1)}")
    print("largest gaps:",sorted(((len(v[0])-1,k) for k,v in res.items()),reverse=True)[:12])
    if "--stage" in sys.argv:
        print("Stage pads not joined to their net's main group:")
        for net,(gs,_) in sorted(res.items()):
            for g_ in gs[1:]:
                st=[f'{p["ref"]}.{p["n"]}' for p in g_ if STAGE.match(p["ref"])]
                if st: print(f"  {net}: {st}")
            st0=[p["ref"] for p in gs[0] if STAGE.match(p["ref"])]
            if st0 and len(gs)>1: print(f"  [{net} main group has {len(gs[0])} pads; {len(gs)-1} other groups, stage parts in main: {len(st0)}]")
    if "--drc" in sys.argv:
        d=json.load(open(sys.argv[sys.argv.index("--drc")+1])); print("KiCad reports",len(d["unconnected_items"]),"unconnected items")
