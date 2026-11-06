#!/usr/bin/env python3
"""Before/after numbers for review. Usage: review_metrics.py <label=board> ..."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C,geo
def area(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
def plen(p): return sum(math.dist(p[i],p[(i+1)%len(p)]) for i in range(len(p)))
def run(B):
    seg,via,fill=C.load(B); g=geo.load(B); o={}
    pad=lambda r,n:next((p["x"],p["y"]) for p in g[r]["pads"] if p["n"]==n)
    buck=[pad("C305","1"),(11.0,58.6),(9.15,60.24),pad("Q3","2"),(5.6,57.2),(7.85,54.58),pad("Q4","2"),pad("C305","2")]
    out=[pad("U10","26"),pad("C309","1"),pad("C309","2"),pad("U10","24"),pad("U10","25")]
    o["Buck loop area, mm2"]=round(area(buck),1); o["Buck loop path, mm"]=round(plen(buck),1)
    o["Output loop area, mm2"]=round(area(out),1); o["Output loop path, mm"]=round(plen(out),1)
    L=lambda n,l=None:sum(math.dist(s["a"],s["b"]) for s in seg if s["net"].endswith(n) and (l is None or s["l"]==l))
    W=lambda n:sorted({s["w"] for s in seg if s["net"].endswith(n)})
    o["Q3 gate length, mm"]=round(L("Q3_G"),2); o["Q4 gate length, mm"]=round(L("Q4_G"),2)
    o["SW2 bridge track width, mm"]=W("BB_SW2")
    Z={z["net"].split("/")[-1]+"@"+z["l"]:z for z in fill}
    def sa(n): return round(sum(area(z["pts"]) for z in fill if z["net"].endswith(n) and z["l"]=="F.Cu"),1)
    o["SW1 top copper, mm2"]=sa("BB_SW1"); o["SW2 top copper, mm2"]=sa("BB_SW2")
    st=[s for s in seg if s["net"].endswith("PORT_RAW") and s["w"]==.25]; o["Pin 11 stub width, mm"]=sorted({s["w"] for s in st})
    # Kelvin
    r1=[s for s in seg if s["l"]=="F.Cu" and s["w"]==.15 and s["net"].endswith("PORT_RAW")]; r2=[s for s in seg if s["l"]=="F.Cu" and s["w"]==.15 and s["net"]=="5V_PORT"]
    P1,P2=pad("R301","1"),pad("R301","2")
    tp=lambda S,c:sorted({(round(e[0],2),round(e[1],2)) for s in S for e in (s["a"],s["b"]) if abs(e[0]-c[0])<.62 and abs(e[1]-c[1])<1.68})
    o["R301 pad 1 sense taps"]=tp(r1,P1); o["R301 pad 2 sense taps"]=tp(r2,P2)
    for lab,b in (("L2 copper around U10 stage, %",(3,41.5,34.5,64)),):
        tot=hit=0; Zs=[z for z in fill if z["l"]=="In1.Cu" and z["net"]=="GND"]
        for i in range(int((b[2]-b[0])/.1)):
            for j in range(int((b[3]-b[1])/.1)):
                q=(b[0]+i*.1,b[1]+j*.1); tot+=1; hit+=any(C.inpoly(q,z) for z in Zs)
        o[lab]=round(100*hit/tot,1)
    PN,NN="/USB3_A1_RX_P","/USB3_A1_RX_N"; Sp=[s for s in seg if s["net"]==PN]; Sn=[s for s in seg if s["net"]==NN]
    o["Pair: P, N CAD length, mm"]=(round(L("A1_RX_P"),2),round(L("A1_RX_N"),2)); sk=L("A1_RX_N")-L("A1_RX_P"); o["Pair: N minus P, mm"]=round(sk,3); o["Pair: estimated skew, ps"]=round(abs(sk)*5.94,1)
    o["Pair: widths, mm"]=sorted({s["w"] for s in Sp+Sn})
    gaps=[]
    for s in Sp:
        n=max(int(math.dist(s["a"],s["b"])/.05),1)
        for i in range(n+1):
            q=(s["a"][0]+(s["b"][0]-s["a"][0])*i/n,s["a"][1]+(s["b"][1]-s["a"][1])*i/n); gaps.append(min(C.d_ps(q,t["a"],t["b"]) for t in Sn)-.1524)
    gaps.sort(); near=[x for x in gaps if x<.17]; o["Pair: gap at design pitch, % of P"]=round(100*len(near)/len(gaps)); o["Pair: gap min, median, max, mm"]=(round(gaps[0],3),round(gaps[len(gaps)//2],3),round(gaps[-1],3))
    Z2=[z for z in fill if z["l"]=="In1.Cu" and z["net"]=="GND"]; t=v=0
    for s in Sp+Sn:
        n=max(int(math.dist(s["a"],s["b"])/.02),1)
        for i in range(n+1):
            q=(s["a"][0]+(s["b"][0]-s["a"][0])*i/n,s["a"][1]+(s["b"][1]-s["a"][1])*i/n); t+=1; v+=not any(C.inpoly(q,z) for z in Z2)
    o["Pair: L2 samples, voids"]=(t,v)
    # stubs: a track end that touches no other track, pad or via on its net
    res={}
    for net in (PN,NN):
        S=[s for s in seg if s["net"]==net]; pads=[p for c in g.values() for p in c["pads"] if p["net"]==net]; n=0
        for s in S:
            for e in (s["a"],s["b"]):
                other=sum(1 for t_ in S if t_ is not s and (math.dist(e,t_["a"])<.01 or math.dist(e,t_["b"])<.01))
                if other==0 and not any(C.d_pr(e,(p["x"],p["y"]),p["sx"]/2,p["sy"]/2)<=.08 for p in pads): n+=1
        res[net.split("_")[-1]]=n
    o["Pair: unintended stub ends, P and N"]=res
    return o
labs=[a.split("=",1) for a in sys.argv[1:]]; R={l:run(b) for l,b in labs}
print("| Measure | "+" | ".join(l for l,_ in labs)+" |"); print("|---"*(len(labs)+1)+"|")
for k in R[labs[0][0]]: print(f"| {k} | "+" | ".join(str(R[l].get(k)) for l,_ in labs)+" |")
