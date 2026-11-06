#!/usr/bin/env python3
"""Builds the 6-layer board from KiCad's exported netlist: footprints, nets, stackup, zones, keepouts and first placement.
IPC was not available, so this writes a .kicad_pcb in KiCad's previous format; `kicad-cli pcb upgrade` then converts it. No routing.
Usage: gen_board.py <exported .net> <output .kicad_pcb>"""
import math,os,re,sys,uuid,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
STD="/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
NS=uuid.UUID("3b0f6c1e-54d2-4b7e-9c33-77a1d2e4b901"); U=lambda s:str(uuid.uuid5(NS,s))
OX,OY=50.0,50.0; W,H=130.0,100.0
# ---------- s-expressions ----------
def parse(t):
    st=[[]]
    for k in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t):
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
def ser(x): return "("+" ".join(ser(i) if isinstance(i,list) else str(i) for i in x)+")"
un=lambda s:s.strip('"') if isinstance(s,str) else s
q=lambda s:'"'+str(s).replace('\\','\\\\').replace('"','\\"')+'"'
f3=lambda v:f"{v:.4f}".rstrip("0").rstrip(".")
# ---------- netlist ----------
tree=parse(open(sys.argv[1]).read()); sec={x[0]:x for x in tree[1:] if isinstance(x,list)}
get=lambda n,k:next((y for y in n if isinstance(y,list) and y and y[0]==k),None)
SHEETS={}
COMPS={}
for c in sec["components"][1:]:
    ref=un(get(c,"ref")[1]); fp=un(get(c,"footprint")[1]); val=un(get(c,"value")[1]); props={}
    for y in c:
        if isinstance(y,list) and y[0]=="property":
            props[un(get(y,"name")[1])]=un(get(y,"value")[1]) if get(y,"value") else ""
    sp=get(c,"sheetpath"); COMPS[ref]=dict(ref=ref,fp=fp,value=val,props=props,names=un(get(sp,"names")[1]),tst=un(get(sp,"tstamps")[1]),uid=un(get(c,"tstamps")[1]),desc=un(get(c,"description")[1]) if get(c,"description") else "",pads={},side="F")
NETS={};NID={"":0}; PADNET={}; NETPADS=collections.defaultdict(list)
for n in sec["nets"][1:]:
    name=un(get(n,"name")[1]); NID[name]=len(NID)
    for y in n:
        if isinstance(y,list) and y[0]=="node":
            r,p=un(get(y,"ref")[1]),un(get(y,"pin")[1]); PADNET[(r,p)]=(name,un(get(y,"pinfunction")[1]) if get(y,"pinfunction") else "",un(get(y,"pintype")[1]) if get(y,"pintype") else ""); NETPADS[name].append((r,p))
# ---------- footprints ----------
FPC={}
def loadfp(fp):
    if fp in FPC: return FPC[fp]
    lib,name=fp.split(":"); path=os.path.join(ROOT,"lib",lib+".pretty",name+".kicad_mod") if lib.startswith("usb-c-hub") else f"{STD}/{lib}.pretty/{name}.kicad_mod"
    t=parse(open(path).read()); items=[y for y in t[2:] if isinstance(y,list) and y[0] not in("version","generator","generator_version","layer","embedded_fonts","embedded_files","uuid")]
    pads=[];crt=[]
    for y in items:
        if y[0]=="pad":
            a=get(y,"at"); s=get(y,"size"); pads.append(dict(num=un(y[1]),kind=y[2],x=float(a[1]),y=float(a[2]),ang=float(a[3]) if len(a)>3 else 0,sx=float(s[1]),sy=float(s[2])))
        if y[0] in("fp_line","fp_rect","fp_poly") and get(y,"layer") and un(get(y,"layer")[1])=="F.CrtYd":
            for z in y:
                if isinstance(z,list) and z[0] in("start","end"): crt.append((float(z[1]),float(z[2])))
                if isinstance(z,list) and z[0]=="pts":
                    for w in z[1:]: crt.append((float(w[1]),float(w[2])))
    if not crt: crt=[(p["x"]-p["sx"]/2,p["y"]-p["sy"]/2) for p in pads]+[(p["x"]+p["sx"]/2,p["y"]+p["sy"]/2) for p in pads]
    FPC[fp]=dict(items=items,pads=pads,bbox=(min(c[0] for c in crt),min(c[1] for c in crt),max(c[0] for c in crt),max(c[1] for c in crt)),descr=get(t,"descr"),tags=get(t,"tags"))
    return FPC[fp]
def rot(x,y,a):
    r=math.radians(a); return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
def xf(c,x,y):
    if c["side"]=="B": y=-y
    dx,dy=rot(x,y,c["rot"]); return (c["x"]+dx,c["y"]+dy)
def wbbox(c,fp,margin=0.0):
    b=fp["bbox"]; pts=[xf(c,b[i],b[j]) for i in(0,2) for j in(1,3)]
    return (min(p[0] for p in pts)-margin,min(p[1] for p in pts)-margin,max(p[0] for p in pts)+margin,max(p[1] for p in pts)+margin)
# ---------- placement ----------
PLACED={}
def overlaps(a,b): return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
OCC={"F":[],"B":[]}
def put(ref,x,y,r=0,side="F",reserve=0.0):
    c=COMPS[ref]; c.update(x=x,y=y,rot=r,side=side); fp=loadfp(c["fp"]); box=wbbox(c,fp)
    PLACED[ref]=box; OCC[side].append((box,ref)); c["box"]=box
    if reserve: OCC[side].append(((box[0]-reserve,box[1]-reserve,box[2]+reserve,box[3]+reserve),ref+"~front"))
    # Through-hole pins block the other side too
    if any(p["kind"] in("thru_hole","np_thru_hole") for p in fp["pads"]):
        other="B" if side=="F" else "F"
        for p in fp["pads"]:
            if p["kind"] in("thru_hole","np_thru_hole"):
                px,py=xf(c,p["x"],p["y"]); m=p["sx"]/2+0.2; OCC[other].append(((px-m,py-m,px+m,py+m),ref+"~th"))
def conn(ref,edge,pos):
    """Connector with its mating face at a board edge and its contacts facing inward."""
    fp=loadfp(COMPS[ref]["fp"]); sig=[p for p in fp["pads"] if p["num"] not in("SH","S","18","19","10_","")]
    if ref in("J4","J5"): sig=[p for p in fp["pads"] if p["num"] not in("10","11")]
    s=1 if sum(p["y"] for p in sig)>0 else -1
    want={"T":(0,1),"B":(0,-1),"L":(1,0),"R":(-1,0)}[edge]
    r=next(a for a in(0,90,180,270) if all(abs(u-v)<1e-6 for u,v in zip(rot(0,s,a),want)))
    c=COMPS[ref]; c.update(x=0,y=0,rot=r,side="F"); b=wbbox(c,fp)
    if edge=="T": x,y=pos,-b[1]
    if edge=="B": x,y=pos,H-b[3]
    if edge=="L": x,y=-b[0],pos
    if edge=="R": x,y=W-b[2],pos
    put(ref,x,y,r)
def pinxy(ref,num):
    c=COMPS[ref]; p=next(p for p in loadfp(c["fp"])["pads"] if p["num"]==num); return xf(c,p["x"],p["y"])
def best_rot(ref,x,y,side="F"):
    """The rotation that puts this IC's pins nearest what they connect to."""
    c=COMPS[ref]; fp=loadfp(c["fp"]); best=None
    for a in (0,90,180,270):
        c.update(x=x,y=y,rot=a,side=side); s=0
        for p in fp["pads"]:
            n=PADNET.get((ref,p["num"]))
            if not n or n[0]=="GND" or len(NETPADS[n[0]])>12: continue
            px,py=xf(c,p["x"],p["y"])
            for r2,_ in NETPADS[n[0]]:
                if r2!=ref and r2 in PLACED:
                    b=PLACED[r2]; s+=math.hypot(px-(b[0]+b[2])/2,py-(b[1]+b[3])/2)
        if best is None or s<best[0]: best=(s,a)
    return best[1]
def ic(ref,x,y,reserve=1.2,r=None,side="F"):
    put(ref,x,y,best_rot(ref,x,y,side) if r is None else r,side,reserve)
# Connectors first: they are fixed by the enclosure
conn("J8","T",26); conn("J1","T",84)
conn("J7","B",20); conn("J2","B",44); conn("J3","B",62); conn("J4","B",84)
conn("J6","R",26); conn("J5","R",70)
# Kept free of parts on the top side for high-speed routing
# Pass 2: M2.5 mounting holes, 4.5 mm in from each corner; through the board, so both sides stay clear
HOLES=[("H1",4.5,4.5),("H2",W-4.5,4.5),("H3",4.5,H-4.5),("H4",W-4.5,H-4.5)]
for _,hx,hy in HOLES:
    for sd in "FB": OCC[sd].append(((hx-3,hy-3,hx+3,hy+3),"hole"))
CORRIDOR=[(77,8,92,16),(74,28,90,46),(90,14,104,20),(108,20,118,34),(44,56,66,68),(50,68,80,80),(84,50,112,62),(86,64,100,84),(30,62,44,70)]
for b in CORRIDOR: OCC["F"].append((b,"corridor"))
# Big ICs and the power stage
ic("U7",76,60,1.5,r=0)
ic("U13",84,22,1.0); ic("U9",99,28,1.2)
ic("U2",62,14,1.0); ic("U34",44,14,1.0); ic("U39",54,32,0.8)
ic("U8",29,68,1.2); ic("U4",44,82,0.8); ic("U5",62,82,0.8)
put("Q1",14,17,0); put("Q2",14,27,0); ic("U35",24,24,0.8)
# Pass 2 power stage. Q4 sits on Q3 with opposite rotations, so Q3 source meets Q4 drain on the left (SW1, under L1 pad 1)
# and Q3 drain meets Q4 source on the right, where the input caps bridge the two: the input loop closes across the pair.
put("Q4",8.5,54.58,180); put("Q3",8.5,60.24,0); put("L1",10.85,46.5,0); ic("U10",22,48,0.8,r=90)
put("C305",12.55,57.3,90)
for x,n in ((13.75,301),(15.22,302),(16.68,303),(18.14,304)): put(f"C{n}",x,57.3,90)
# Output caps bridge U10's VOUT pins 11,12 and PGND pins 9,10; R301 and the sense chain run up from there
for x,n in ((25.2,309),(27.2,310),(29.2,311),(31.2,312)): put(f"C{n}",x,47.75,270)
put("C306",19.23,44.07,90); put("C308",18.89,46.95,180); put("C307",18.89,48.65,180)
# U10 control parts, each in line with its pin. Their ground pads join the AGND star, not the power ground.
for ref,x,r_ in (("R309",20.44,90),("C324",21.4,90),("R308",22.35,90),("R307",23.3,90),("R303",24.25,90)): put(ref,x,44.15,r_)
put("C323",20.92,42.7,0); put("R302",24.25,42.25,270)
put("C322",23.5,51.4,270); put("R306",24.55,51.4,270); put("R305",22.55,51.85,270); put("R304",22.0,54.0,90); put("C325",21.45,51.83,270); put("R310",25.5,53.84,0)
put("R301",28.7,44.1,0); put("R340",28.2,41.15,90); put("R341",29.2,41.15,90)
put("C350",28.7,39.7,0); put("U36",28.7,37.5,0); put("C351",31.66,36.55,0)
for b in ((11.9,51.8,20.2,55.9),(11.9,58.9,20.2,63.6),(24.2,49.6,33,51.6),(18.4,40.85,24.8,45.5),(20.8,50.4,26.8,55.5),(32.3,41.9,36,46.3)): OCC["F"].append((b,"power pour"))
for i,n in enumerate(range(313,321)):
    put(f"C{n}",38.0+(i%2)*10.0,38.5+(i//2)*5.6,0)
# Pass 2 port switches: OUT toward the connector with the bulk cap between them
put("U14",36.84,88.45,270); put("C806",39.27,89.02,90); put("C805",39.45,87.06,0); put("R807",36.84,91.5,270)
put("U15",54.84,88.45,270); put("C856",57.27,89.02,90); put("C855",57.45,87.06,0); put("R857",54.84,91.5,270)
put("U16",73.35,81.4,270); put("C901",76.75,80.95,90); put("R900",73.35,84.55,270); put("C900",74.3,78.4,90)
put("U37",107.7,77.0,0); put("C951",111.85,78.1,270); put("R950",109.3,79.7,270)
ic("U11",24,36,0.5); ic("U12",58,50,0.5); ic("U38",106,44,0.5)
# C1026 and R1008 bridge the J7 chassis barrier: one pad on each side of its 2 mm band
J7b=COMPS["J7"]["box"]; BARX=J7b[2]+3.0; sy=pinxy("J7","19")[1]
put("C1026",BARX,sy+5.1,0); put("R1008",BARX,sy+2.54,0)
# Nothing else sits on the barrier band; only C1026 and R1008 cross it
_y0=min(pinxy("J7","18")[1],pinxy("J7","19")[1])-5.0
for sd in "FB":
    for b in ((J7b[0]-2.0,_y0,J7b[0],H),(J7b[2]+2.0,_y0,J7b[2]+4.0,H)): OCC[sd].append((b,"J7 barrier"))
# ---------- passives by host ----------
HOST={}
def host(h,*refs):
    for r in refs: HOST[r]=h
rng=lambda p,a,b:[f"{p}{i}" for i in range(a,b+1)]
host("J8",*rng("C",101,106),"R101","D101","R107","U55","F1","C107")
host("Q2","C110","C111","C112"); host("U35","L101","C113","C108","R102","R103","R104","R105","R106","C109","D103")
host("J1",*rng("C",201,206),"R201","D201","U44","U45","U17","U18","R403","R404")
host("U2","C207",*rng("C",211,217),*rng("R",211,218),"R291","R292","U42")
host("U34",*rng("C",231,237),*rng("R",231,238),"R293","R294","U43")
host("U39",*rng("C",281,285),"R281","R282","R283",*rng("R",295,299),"J9")
host("Q3",*rng("C",301,305)); host("U10",*rng("C",306,308),*rng("R",302,310),*rng("C",322,324))
host("L1",*rng("C",309,312),"R301"); host("C313","C321","U36","R340","R341","C350","C351")
host("U10","U11"); host("U11",*rng("C",330,335),*rng("R",320,326),"D301","D302","D303","L2")
host("U11","U12","U38"); host("U12","C340","C341","C342","L3","R330","R331"); host("U38","C343","C344","C345","C347","L4",*rng("R",332,334))
host("U13",*rng("C",401,419),"R401","R402",*rng("R",405,409))
host("U9",*rng("C",501,515),*rng("R",501,510),"Y3","J10")
host("J6","U33","U40","U41","F601","C601",*rng("R",601,604))
# TX AC caps: each pair side by side at its U7 pins, pad 1 toward U7, so the pair stays coupled and P/N order is kept
for ref,x,y,r_ in (("C724",68.4,57.29,180),("C725",68.4,58.31,180),("C726",68.4,60.89,180),("C727",68.4,61.91,180),("C728",72.09,69.0,270),("C729",73.11,69.0,270),("C730",74.89,69.0,270),("C731",75.91,69.0,270),("C732",78.31,51.4,90),("C733",77.29,51.4,90)): put(ref,x,y,r_)
# Held at their reviewed positions so the cap moves above do not reflow the auto-placer
for ref,x,y,r_ in [('R703', 65.0, 50.7, 90), ('C341', 58.0, 53.45, 0), ('R724', 80.0, 48.3, 90), ('C342', 54.0, 50.0, 90), ('R715', 78.0, 49.9, 0), ('R706', 60.5, 54.5, 90), ('R718', 83.0, 71.338, 0), ('R707', 85.5, 63.1, 0), ('C723', 67.0, 57.6, 90), ('R704', 62.5, 55.2, 0), ('D701', 66.0, 53.1, 0), ('R723', 63.5, 52.0, 90), ('R727', 87.0, 49.2, 0), ('R719', 83.0, 72.838, 0), ('R331', 61.5, 51.55, 90), ('R330', 61.5, 49.05, 90), ('R709', 85.0, 65.0, 90), ('R721', 81.0, 74.338, 90), ('R711', 85.0, 67.2, 90), ('R725', 78.0, 48.7, 0), ('R714', 84.5, 49.3, 0), ('R713', 80.5, 50.0, 0), ('R720', 85.0, 71.838, 90), ('R716', 82.0, 48.5, 0), ('R717', 84.0, 69.338, 90), ('R728', 76.0, 49.162, 90), ('R708', 82.5, 50.7, 90), ('R705', 63.0, 53.6, 0), ('R726', 82.0, 47.162, 0)]+[('R701', 67.0, 51.1, 0), ('R702', 67.0, 49.6, 0), ('R712', 69.0, 48.162, 90), ('R722', 90.5, 62.8, 0)]+[('C409', 86.0, 26.463, 0), ('U44', 91.0, 3.215, 90), ('C407', 91.0, 23.8, 90), ('C206', 93.5, 3.215, 90), ('C201', 93.0, 5.715, 0), ('R409', 74.0, 23.963, 90), ('C204', 90.5, 1.215, 0), ('D201', 93.5, 8.215, 90), ('C410', 83.5, 26.463, 0), ('C406', 91.0, 21.5, 90), ('C414', 78.5, 26.0, 90), ('C411', 81.0, 26.463, 0), ('R403', 76.0, 9.215, 90), ('R404', 75.0, 6.915, 0), ('U17', 90.5, 6.215, 0), ('U18', 77.5, 6.215, 0), ('R402', 75.5, 23.0, 90), ('R408', 75.5, 25.463, 90), ('C205', 88.0, 16.715, 0), ('U45', 77.0, 3.415, 90), ('C419', 77.0, 23.963, 90), ('C402', 83.0, 17.537, 0), ('R401', 77.0, 26.1, 90)]: put(ref,x,y,r_)
# Up 1 mm so the J4 RX pair can converge between its lands and turn with both traces coupled, which removes the breakout skew.
# U25 sits with its TX lands centred on J4.8 and J4.9; U26 clears it
put("U25",81.75,81.15,90); put("U26",84.8,81.15,90)
# Rotated so IO order matches J2, J3 and U4, U5 along the lane
put("U20",46.0,89.085,270); put("U23",64.0,89.085,270)
host("U7",*rng("C",701,733),*rng("R",701,728),"D701","Y1")
for nm,j,e,mx,sw,nand,nor,n in (("C1","J2",("U19","U20","U21"),"U4","U14","U47","U48",800),("C2","J3",("U22","U23","U24"),"U5","U15","U51","U52",850)):
    host(j,*e,sw); host(sw,nand,nor,f"C{n+3}",f"C{n+4}",f"C{n+5}",f"C{n+6}",f"R{n+7}",f"R{n+8}"); host(mx,f"C{n}",f"C{n+1}",f"C{n+2}",*[f"R{n+k}" for k in range(7)])
host("U4","Q5","R899","C899")
for nm,j,e,sw,a,n in (("A1","J4",("U25","U26"),"U16","U53",900),("A2","J5",("U27","U28"),"U37","U54",950)):
    host(j,*e,sw); host(sw,a,f"R{n}",f"C{n}",f"C{n+1}",f"C{n+2}",f"C{n+3}")
host("U8",*rng("C",1001,1021),"R1001","L1001","R1002","R1003","R1004","R1009","Y2")
host("J7",*rng("C",1022,1026),*rng("R",1005,1008))
BOTTOM=set(rng("C",701,719)+rng("C",1001,1015)+rng("C",501,512))
# Search positions nearest the part's target
OFFS=sorted({(dx*0.5,dy*0.5) for dx in range(-100,101) for dy in range(-100,101)},key=lambda o:o[0]**2+o[1]**2)
def target(ref,h):
    """The point the part must be near: the host pad it shares a net with, the lowest-fanout net first."""
    c=COMPS[ref]; fp=loadfp(c["fp"]); best=None
    for p in fp["pads"]:
        n=PADNET.get((ref,p["num"]))
        if not n or n[0]=="GND": continue
        for r2,pn in NETPADS[n[0]]:
            if r2==h:
                try: t=pinxy(h,pn)
                except StopIteration: continue
                k=len(NETPADS[n[0]])
                if best is None or k<best[0]: best=(k,t)
    if best: return best[1]
    b=PLACED[h]; return ((b[0]+b[2])/2,(b[1]+b[3])/2)
used=collections.Counter()
def place_near(ref,h,side="F",gap=0.25,limit=None):
    c=COMPS[ref]; fp=loadfp(c["fp"]); t=target(ref,h)
    k=len(fp["pads"])
    for dx,dy in OFFS:
        for a in (0,90,180,270):
            c.update(x=round((t[0]+dx)*2)/2,y=t[1]+dy,rot=a,side=side); b=wbbox(c,fp,gap)
            if b[0]<0.3 or b[1]<0.3 or b[2]>W-0.3 or b[3]>H-0.3: continue
            if any(overlaps(b,o[0]) for o in OCC[side]): continue
            put(ref,c["x"],c["y"],a,side); return True
    raise SystemExit(f"no room for {ref}")
order=[]
def depth(r):
    d=0
    while r in HOST: r=HOST[r]; d+=1
    return d
big=lambda r:len(loadfp(COMPS[r]["fp"])["pads"])
todo=[r for r in COMPS if r not in PLACED]
missing=[r for r in todo if r not in HOST]
if missing: sys.exit(f"no host for {missing}")
def rank(r):
    return (depth(r),0 if r[0] in "UQ" else 1 if r[0] in "YL" else 2,-big(r),r)
for r in sorted(todo,key=rank):
    place_near(r,HOST[r],"B" if r in BOTTOM else "F",0.2)
# ---------- board file ----------
LAYERS=[(0,"F.Cu","signal"),(4,"In1.Cu","power"),(6,"In2.Cu","mixed"),(8,"In3.Cu","power"),(10,"In4.Cu","power"),(2,"B.Cu","signal"),(9,"F.Adhes",'user "F.Adhesive"'),(11,"B.Adhes",'user "B.Adhesive"'),(13,"F.Paste","user"),(15,"B.Paste","user"),(5,"F.SilkS",'user "F.Silkscreen"'),(7,"B.SilkS",'user "B.Silkscreen"'),(1,"F.Mask","user"),(3,"B.Mask","user"),(17,"Dwgs.User",'user "User.Drawings"'),(19,"Cmts.User",'user "User.Comments"'),(21,"Eco1.User",'user "User.Eco1"'),(23,"Eco2.User",'user "User.Eco2"'),(25,"Edge.Cuts","user"),(27,"Margin","user"),(31,"F.CrtYd",'user "F.Courtyard"'),(29,"B.CrtYd",'user "B.Courtyard"'),(35,"F.Fab","user"),(33,"B.Fab","user")]
def cu(n,t): return f'(layer "{n}" (type "copper") (thickness {t}))'
def die(n,kind,t,mat,er): return f'(layer "{n}" (type "{kind}") (thickness {t}) (material "{mat}") (epsilon_r {er}) (loss_tangent 0.02))'
# The fab's published six-layer stackup 06161H-3313 (order thickness 1.6 mm, about 1.54 mm by layer sum): 0.0994 mm prepreg to the planes sets the impedance widths in the net classes
STACK=['(layer "F.SilkS" (type "Top Silk Screen"))','(layer "F.Paste" (type "Top Solder Paste"))','(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))',cu("F.Cu",0.035),die("dielectric 1","prepreg",0.0994,"3313",4.1),cu("In1.Cu",0.0152),die("dielectric 2","core",0.55,"FR4",4.6),cu("In2.Cu",0.0152),die("dielectric 3","prepreg",0.1088,"2116",4.16),cu("In3.Cu",0.0152),die("dielectric 4","core",0.55,"FR4",4.6),cu("In4.Cu",0.0152),die("dielectric 5","prepreg",0.0994,"3313",4.1),cu("B.Cu",0.035),'(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))','(layer "B.Paste" (type "Bottom Solder Paste"))','(layer "B.SilkS" (type "Bottom Silk Screen"))','(copper_finish "ENIG")','(dielectric_constraints no)']
o=['(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "9.0")','(general (thickness 1.6) (legacy_teardrops no))','(paper "A3")','(layers '+" ".join(f'({i} "{n}" {t})' for i,n,t in LAYERS)+')']
o.append('(setup (stackup '+" ".join(STACK)+') (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no) (tenting front back) (pcbplotparams (layerselection 0x00000000_00000000_55555555_5755f5ff) (plot_on_all_layers_selection 0x00000000_00000000_00000000_00000000) (outputdirectory "")))')
for name,i in NID.items(): o.append(f'(net {i} {q(name)})')
FLIP=lambda s:s.replace('"F.','"\0').replace('"B.','"F.').replace('"\0','"B.')
def tx(x,side,rotd):
    """Copy one footprint item, mirrored for the bottom side."""
    if not isinstance(x,list): return FLIP(x) if side=="B" and isinstance(x,str) and x.startswith('"') and x[1:3] in("F.","B.") else x
    if side=="B" and x and x[0] in("start","end","mid","center","xy") and len(x)>=3:
        return [x[0],x[1],f3(-float(x[2]))]+x[3:]
    return [tx(y,side,rotd) for y in x]
for ref,c in COMPS.items():
    fp=loadfp(c["fp"]); side=c["side"]; lay="B.Cu" if side=="B" else "F.Cu"; big_=big(ref)>4 or ref[0] in "JUQY"
    a=(-c["rot"])%360 if side=="B" else c["rot"]
    # c["rot"] is used with the y-mirrored local frame, which is how KiCad stores a flipped part
    s=[f'(footprint {q(c["fp"])} (layer "{lay}") (uuid "{U("fp"+ref)}") (at {f3(OX+c["x"])} {f3(OY+c["y"])} {f3(c["rot"])})']
    if fp["descr"]: s.append(ser(fp["descr"]))
    if fp["tags"]: s.append(ser(fp["tags"]))
    def prop(name,val,layer,hide,dy=0,sz=0.8):
        sl=('B.' if side=="B" else 'F.')+layer
        mir=' (justify mirror)' if side=="B" else ''
        h=' (hide yes)' if hide else ''
        return f'(property {q(name)} {q(val)} (at 0 {f3(dy)} {f3(c["rot"])}) (layer "{sl}"){h} (uuid "{U(name+ref)}") (effects (font (size {sz} {sz}) (thickness {sz*0.15:.3f})){mir}))'
    by=fp["bbox"]
    s.append(prop("Reference",ref,"SilkS" if big_ else "Fab",False,(by[1]-0.8) if side!="B" else -(by[1]-0.8)))
    s.append(prop("Value",c["value"],"Fab",True))
    s.append(prop("Datasheet",c["props"].get("Datasheet","") or "","Fab",True))
    s.append(prop("Description",c["desc"],"Fab",True))
    for k in("MPN","Manufacturer","LCSC"):
        if k in c["props"]: s.append(prop(k,c["props"][k],"Fab",True))
    s.append(f'(path "{c["tst"]}{c["uid"]}") (sheetname {q(c["names"])}) (sheetfile {q(c["props"].get("Sheetfile",""))})')
    dnp=c["props"].get("dnp") is not None or "dnp" in c["props"]
    has_th=any(p["kind"] in("thru_hole",) for p in fp["pads"]); smd=any(p["kind"]=="smd" for p in fp["pads"])
    attrs=("through_hole" if has_th and not smd else "smd")+(" dnp exclude_from_bom" if dnp else "")
    s.append(f'(attr {attrs})')
    k=0
    for it in fp["items"]:
        if it[0] in("property","attr","fp_text","descr","tags","sheetname","sheetfile","path","duplicate_pad_numbers_are_jumpers","solder_mask_margin_x"): continue
        if it[0]=="pad":
            y=tx(it,side,0); num=un(it[1]); a_=get(y,"at")
            xx,yy=float(get(it,"at")[1]),float(get(it,"at")[2]); ang=float(get(it,"at")[3]) if len(get(it,"at"))>3 else 0
            if side=="B": yy=-yy; ang=-ang
            ang2=(ang+c["rot"])%360
            y=[e for e in y if not(isinstance(e,list) and e[0] in("uuid","net","pinfunction","pintype","at"))]
            ins=[["at",f3(xx),f3(yy),f3(ang2)]]
            if num and (ref,num) in PADNET:
                n=PADNET[(ref,num)]; 
                ins.append(["net",str(NID[n[0]]),q(n[0])])
                if n[1]: ins.append(["pinfunction",q(n[1])])
                if n[2]: ins.append(["pintype",q(n[2])])
            ins.append(["uuid",q(U(f"{ref}pad{num}{k}"))]); k+=1
            s.append(ser(y[:4]+ins+y[4:]))
        elif it[0]=="model":
            s.append(ser(it))
        else:
            y=tx(it,side,0); y=[e for e in y if not(isinstance(e,list) and e[0]=="uuid")]+[["uuid",q(U(f"{ref}g{k}"))]]; k+=1; s.append(ser(y))
    s.append(')'); o.append("\n".join(s))
# Outline
o.append(f'(gr_rect (start {OX} {OY}) (end {OX+W} {OY+H}) (stroke (width 0.05) (type default)) (fill no) (layer "Edge.Cuts") (uuid "{U("edge")}"))')
def poly(pts): return "(polygon (pts "+" ".join(f"(xy {f3(OX+x)} {f3(OY+y)})" for x,y in pts)+"))"
def zone(net,layer,pts,name,prio=0):
    return f'(zone (net {NID[net]}) (net_name {q(net)}) (layer "{layer}") (uuid "{U("z"+name)}") (name {q(name)}) (hatch edge 0.5) (priority {prio}) (connect_pads (clearance 0.2)) (min_thickness 0.2) (filled_areas_thickness no) (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4) (island_removal_mode 0)) {poly(pts)})'
def keep(name,layers,pts,tracks="allowed",vias="allowed",pour="not_allowed"):
    ls=" ".join(q(l) for l in layers)
    return f'(zone (net 0) (net_name "") (layers {ls}) (uuid "{U("k"+name)}") (name {q(name)}) (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no) (keepout (tracks {tracks}) (vias {vias}) (pads allowed) (copperpour {pour}) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) {poly(pts)})'
m=0.4; R=[(m,m),(W-m,m),(W-m,H-m),(m,H-m)]
o.append(zone("GND","In1.Cu",R,"L2 GND plane")); o.append(zone("GND","In4.Cu",R,"L5 GND plane"))
# L3 logic pours and L4 power pours are starting outlines for routing
o.append(zone("3V3","In2.Cu",[(m,62),(W-m,62),(W-m,H-m),(m,H-m)],"L3 3V3"))
o.append(zone("1V15_CORE","In2.Cu",[(60,44),(92,44),(92,61),(60,61)],"L3 1V15"))
o.append(zone("1V2_VIDEO","In2.Cu",[(92,14),(112,14),(112,42),(92,42)],"L3 1V2"))
# V_HV reaches down over the input stage (Q3 drain, input caps, U10 VIN); 5V_PORT takes the rest
o.append(zone("V_HV","In3.Cu",[(m,m),(72,m),(72,36.4),(19,36.4),(19,50),(23,50),(23,64),(m,64)],"L4 V_HV"))
o.append(zone("5V_PORT","In3.Cu",[(19.5,36.9),(W-m,36.9),(W-m,H-m),(m,H-m),(m,64.5),(23.5,64.5),(23.5,49.5),(19.5,49.5)],"L4 5V_PORT"))
ALLCU=["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
# U35 pad 13 stays floating: no pour, vias or tracks near it on any layer
c=COMPS["U35"]; p13=next(p for p in loadfp(c["fp"])["pads"] if p["num"]=="13")
cx,cy=xf(c,p13["x"],p13["y"]); hx,hy=(p13["sx"]/2+0.15,p13["sy"]/2+0.15) if c["rot"]%180==0 else (p13["sy"]/2+0.15,p13["sx"]/2+0.15)
o.append(keep("U35 pad 13 float",ALLCU,[(cx-hx,cy-hy),(cx+hx,cy-hy),(cx+hx,cy+hy),(cx-hx,cy+hy)],"not_allowed","not_allowed"))
# J7 chassis barrier: 2 mm band with no pour on any layer, around the jack's shield and front
b=COMPS["J7"]["box"]; s18,s19=pinxy("J7","18"),pinxy("J7","19")
yb=min(s18[1],s19[1])-5.0; x0,x1=max(b[0]-2.0,0.0),b[2]+4.0
band=[(x0,yb),(x1,yb),(x1,H),(x1-2,H),(x1-2,yb+2),(x0+2 if x0>0 else 2,yb+2),(x0+2 if x0>0 else 2,H),(x0,H)]
o.append(keep("J7 chassis barrier 2 mm",ALLCU,band))
# Pass 2: the L3 and L4 logic and power pours also stay out of the jack's chassis area inside the barrier
o.append(keep("J7 chassis area",["In2.Cu","In3.Cu"],[(x0+2,yb+2),(x1-2,yb+2),(x1-2,H),(x0+2,H)]))
# Pass 2: mounting holes are board-only, so the schematic's 415 parts and 491 nets do not change
for ref,hx,hy in HOLES:
    t=lambda k,v,yy,lay:f'(property "{k}" {q(v)} (at 0 {yy} 0) (layer "{lay}") (uuid "{U(ref+k)}") (effects (font (size 1 1) (thickness 0.15))))'
    circ=lambda lay,r_,w:f'(fp_circle (center 0 0) (end {r_} 0) (stroke (width {w}) (type default)) (fill no) (layer "{lay}") (uuid "{U(ref+lay)}"))'
    o.append(f'''(footprint "MountingHole:MountingHole_2.7mm_M2.5_Pad" (layer "F.Cu") (uuid "{U(ref)}") (at {f3(OX+hx)} {f3(OY+hy)})
(descr "Mounting hole M2.5, 2.7 mm drill, 5.0 mm pad, GND") {t("Reference",ref,-3.75,"F.SilkS")} {t("Value","M2.5 GND",3.75,"F.Fab")}
(attr through_hole board_only exclude_from_pos_files exclude_from_bom) {circ("F.CrtYd",2.75,0.05)} {circ("B.CrtYd",2.75,0.05)} {circ("F.Fab",2.5,0.1)}
(pad "1" thru_hole circle (at 0 0) (size 5 5) (drill 2.7) (layers "*.Cu" "*.Mask") (net {NID["GND"]} "GND") (zone_connect 1) (uuid "{U(ref+"pad")}")))''')
# Stage U10: power-stage copper, gates, sense pairs and AGND, following TI SLVSFC5 section 10
def track(net,pts,w=0.15,layer="F.Cu"):
    for i,(a_,b_) in enumerate(zip(pts,pts[1:])):
        o.append(f'(segment (start {f3(OX+a_[0])} {f3(OY+a_[1])}) (end {f3(OX+b_[0])} {f3(OY+b_[1])}) (width {w}) (layer "{layer}") (net {NID[net]}) (uuid "{U(net+layer+str(i)+str(a_)+str(b_))}"))')
def via(net,x,y,size=0.45,drill=0.3):
    o.append(f'(via (at {f3(OX+x)} {f3(OY+y)}) (size {size}) (drill {drill}) (layers "F.Cu" "B.Cu") (net {NID[net]}) (uuid "{U("v"+net+str(x)+str(y))}"))')
def pour(net,layer,pts,name,prio=5):
    o.append(f'(zone (net {NID[net]}) (net_name {q(net)}) (layer "{layer}") (uuid "{U("z"+name)}") (name {q(name)}) (hatch edge 0.5) (priority {prio}) (connect_pads yes (clearance 0.127)) (min_thickness 0.15) (filled_areas_thickness no) (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4) (island_removal_mode 0)) {poly(pts)})')
PR="/power_rails/"; SW1,SW2,RAW=PR+"BB_SW1",PR+"BB_SW2",PR+"PORT_RAW"
# Top-layer power copper
pour(SW1,"F.Cu",[(4.7,48.0),(8.1,48.0),(9.85,52.2),(9.85,56.85),(7.1,57.75),(7.1,61.25),(4.7,61.25)],"F SW1")
pour(SW2,"F.Cu",[(15.6,46.4),(18.6,46.4),(18.75,47.35),(20.1,47.4),(20.75,47.7),(21.3,47.81),(21.3,48.19),(20.75,48.0),(20.1,48.0),(17.6,48.3),(15.6,48.3)],"F SW2")
pour("V_HV","F.Cu",[(7.3,58.0),(11.9,58.0),(11.9,57.65),(19.0,57.65),(19.0,63.3),(7.3,63.3)],"F V_HV input")
pour("GND","F.Cu",[(10.9,53.15),(19.0,53.15),(19.0,56.95),(10.9,56.95)],"F PGND input")
pour(RAW,"F.Cu",[(24.5,47.3),(24.5,46.2),(25.0,46.1),(25.0,42.3),(25.7,42.3),(25.7,45.9),(32.1,45.95),(32.1,47.3)],"F PORT_RAW")
pour("GND","F.Cu",[(24.5,48.2),(32.1,48.2),(32.1,51.6),(25.2,51.6),(25.2,49.3),(24.5,49.3)],"F PGND output")
pour("5V_PORT","F.Cu",[(31.7,42.3),(36.0,42.3),(36.0,45.9),(31.7,45.9)],"F 5V_PORT")
pour(RAW,"B.Cu",[(21.2,45.4),(23.7,45.4),(23.7,47.25),(24.7,47.25),(24.7,46.4),(32.1,46.4),(32.1,47.35),(25.0,47.35),(24.7,47.9),(24.0,48.1),(21.2,48.1)],"B VOUT area")
# Stitching vias, every transition at least 5
for x in (12.6,13.8,15.0,16.2,17.4,18.6):
    for y in (59.5,60.8): via("V_HV",x,y)
for x,y in ((12.4,53.9),(12.4,55.1),(14.5,54.0),(15.7,54.0),(16.9,54.0),(18.1,54.0),(14.5,55.2),(15.7,55.2),(16.9,55.2),(18.1,55.2)): via("GND",x,y)
for x in (25.8,26.8,27.8,28.8,29.8,30.8,31.8):
    for y in (50.2,51.1): via("GND",x,y)
for y in (42.8,43.6,44.4,45.2): via("5V_PORT",33.0,y)
for x in (26.2,28.2,30.2): via(RAW,x,46.8)
for x in (21.6,22.4): via("GND",x,48.625); via(RAW,x,47.375)
# FRS capacitors: three vias on each pad to their planes
for i,n in enumerate(range(313,321)):
    for pad,net,dx in (("1","5V_PORT",-1.2),("2","GND",1.2)):
        x_,y_=pinxy(f"C{n}",pad)
        for dy in (-0.8,0,0.8): via(net,x_+dx,y_+dy)
# U10 bars tie to their pins under the package; pin 12 stays out so it remains the ISP sense
track(RAW,[pinxy("U10","26"),pinxy("U10","11")],0.25); track(RAW,[(23.95,47.375),(24.6,47.375)],0.25)
track("GND",[(22.0,48.625),(23.638,48.625)],0.25); track("GND",[(23.95,48.625),(24.6,48.625)],0.25)
track(SW2,[(20.4,47.75),(21.4,48.0)],0.25)
# Bootstrap and VCC
track(PR+"BB_BOOT2",[(20.05,46.95),(19.45,46.95)],0.2)
track(PR+"BB_BOOT1",[(20.05,48.25),(19.75,48.25),(19.37,48.63)],0.2)
track(PR+"BB_VCC",[(20.05,46.375),(19.4,45.725),(19.4,45.2)],0.25)
track(SW1,[(20.05,49.05),(19.5,49.6)],0.2); via(SW1,19.5,49.6)
track(SW1,[(19.5,49.6),(18.91,49.6),(18.41,49.1),(18.41,48.8)],0.2)
# Gates. Q4 runs on top beside the PGND pour; Q3 and its SW1 return run together on B.Cu, as in TI's example
track(PR+"Q4_G",[pinxy("Q4","4"),(18.025,pinxy("Q4","4")[1]),(20.51,pinxy("Q4","4")[1]-2.485)],0.35); track(PR+"Q4_G",[(20.51,pinxy("Q4","4")[1]-2.485),(20.51,49.95)],0.2)
track(PR+"Q3_G",[(21.0,49.95),(21.0,50.6),(20.9,50.7)],0.2); via(PR+"Q3_G",20.9,50.7)
track(PR+"Q3_G",[(20.9,50.7),(20.75,50.85),(11.2,50.85),(4.75,57.3),(4.75,62.2)],0.3,"B.Cu"); via(PR+"Q3_G",4.75,62.2); track(PR+"Q3_G",[(4.75,62.2),pinxy("Q3","4")],0.25)
track(SW1,[(19.5,49.6),(19.5,50.4),(11.0,50.4),(5.4,56.0),(4.9,56.0)],0.3,"B.Cu"); via(SW1,4.9,56.0)
# VIN, EN, PG, DITH, FSW
# C325 is pin 3's own bypass: pin, then capacitor, then L4; its ground goes straight to L2, not to the AGND bus
c25a,c25b=pinxy("C325","1"),pinxy("C325","2")
track("V_HV",[(21.5,50.0),(21.5,c25a[1])],0.25); track("V_HV",[(21.5,c25a[1]),(20.95,c25a[1])],0.25); via("V_HV",20.95,51.35)
track("GND",[c25b,(20.95,c25b[1])],0.25); via("GND",20.95,c25b[1]); track("GND",[c25b,(c25b[0],52.88)],0.25); via("GND",c25b[0],52.88)
track(PR+"BB_EN",[(22.0,50.0),pinxy("R304","2")]); r51=pinxy("R305","1"); track(PR+"BB_EN",[(22.0,r51[1]-(r51[0]-22.0)),r51])
track("V_HV",[pinxy("R304","1"),(22.0,55.1)],0.2); via("V_HV",22.0,55.1)
PGNET="/PORT_RAIL_PG"; u39=pinxy("U39","10")
track(PGNET,[(22.5,50.0),(22.5,50.35),(22.75,50.6)]); via(PGNET,22.75,50.6)
track(PGNET,[(22.75,50.6),(22.75,53.59),(23.0,53.84),(26.4,53.84)],0.15,"In2.Cu"); via(PGNET,26.4,53.84)
track(PGNET,[pinxy("R310","2"),(26.4,53.84)])
track(PGNET,[(26.4,53.84),(32.4,53.84),(32.4,41.3),(u39[0]-0.9,41.3),(u39[0]-0.9,u39[1])],0.15,"In2.Cu"); via(PGNET,u39[0]-0.9,u39[1]); track(PGNET,[(u39[0]-0.9,u39[1]),u39])
track(PR+"BB_DITH",[(23.49,50.0),(23.49,pinxy("C322","1")[1])])
r61=pinxy("R306","1"); track(PR+"BB_FSW",[(23.95,49.125),(24.2,49.125),(24.2,r61[1]-(r61[0]-24.2)),r61])
# Compensation, limit, mode and feedback
YP=pinxy("R309","1")[1]; YB=pinxy("R309","2")[1]
track(PR+"BB_COMP",[(21.0,45.85),(21.0,YP)]); track(PR+"BB_COMP",[(20.44,YP),(21.4,YP)])
track("Net-(C323-Pad1)" if "Net-(C323-Pad1)" in NID else PADNET[("C323","1")][0],[pinxy("R309","2"),pinxy("C323","1")])
track(PR+"BB_ILIM",[(21.5,45.85),(21.5,YP+0.85),(22.35,YP)])
track(PR+"BB_MODE",[(22.5,45.85),(22.5,YP+0.8),(23.3,YP)])
track(PR+"BB_FB",[(23.0,45.85),(24.19,YP),(24.25,YP)])
r22=pinxy("R302","2"); track(PR+"BB_FB",[(24.25,YP),(24.8,YP-0.55),(24.8,r22[1]+0.55),r22])
track("5V_PORT",[pinxy("R302","1"),(24.25,41.15)]); via("5V_PORT",24.25,41.15)
# AGND: control grounds gather on their own copper and meet power ground only at C306's ground pad
track("GND",[(21.4,YB),(24.25,YB)],0.2)
c23=pinxy("C323","2"); c06=pinxy("C306","2")
track("GND",[c23,(21.4,YB)],0.2); track("GND",[c23,(c23[0],42.4),(c23[0]-0.25,42.15),(c06[0]+0.25,42.15),(c06[0],42.4),c06],0.2)
via("GND",18.58,c06[1]); track("GND",[c06,(18.58,c06[1])],0.25)
A=(25.2,47.75); B=(23.5,52.75)
track("GND",[(23.95,48.125),(24.55,48.125),(24.925,47.75),A]); via("GND",*A); via("GND",*B)
track("GND",[(18.58,c06[1]),(18.58,46.98),(19.6,48.0),(25.2,48.0),(25.2,49.5),(23.5,51.2),B],0.2,"In2.Cu"); track("GND",[(25.2,48.0),A],0.2,"In2.Cu")
r5=pinxy("R305","2"); c22=pinxy("C322","2"); r6=pinxy("R306","2")
track("GND",[r5,(23.5,r5[1]),c22]); track("GND",[(23.5,r5[1]),(r6[0],r5[1]),r6]); track("GND",[(23.5,r5[1]),B])
for n_,c_ in (("A",A),("B",B)):
    o.append(keep("AGND antipad "+n_,["In1.Cu","In4.Cu"],[(c_[0]-0.45,c_[1]-0.45),(c_[0]+0.45,c_[1]-0.45),(c_[0]+0.45,c_[1]+0.45),(c_[0]-0.45,c_[1]+0.45)]))
# R301 sense: two independent pairs from the pads' inner edges; load current enters at the pads' outer edges
r1,r2=pinxy("R301","1"),pinxy("R301","2"); yk=r1[1]; xm=(r1[0]+r2[0])/2
r40=pinxy("R340","1"); track(RAW,[(r1[0]+0.56,yk),(xm-0.15,yk),(xm-0.15,r40[1]+(xm-0.15-r40[0])),r40])
r41=pinxy("R341","1"); track("5V_PORT",[(r2[0]-0.56,yk),(xm+0.15,yk),(xm+0.15,r41[1]+(r41[0]-xm-0.15)),r41])
xa=pinxy("R340","2")[0]; xb=pinxy("R341","2")[0]; yc=pinxy("C350","1")[1]; track(PR+"INA_P",[pinxy("R340","2"),(xa,yc),(xa,38.6)])
track(PR+"INA_N",[pinxy("R341","2"),(xb,yc),(xb,38.55)])
ISPV=(24.2,46.9); ISNV=(24.3,45.95); RP=(26.7,42.9); RN=(30.7,43.35)
track(RAW,[(r1[0]+0.56,RP[1]),RP]); via(RAW,*RP); via(RAW,*ISPV); track(RAW,[(23.95,46.875),ISPV])
track("5V_PORT",[(r2[0]-0.56,RN[1]),RN]); via("5V_PORT",*RN); via("5V_PORT",*ISNV); track("5V_PORT",[(23.95,46.325),ISNV])
track(RAW,[RP,(26.55,43.05),(25.85,43.05),(23.85,45.05),(23.85,46.55),ISPV],0.15,"In2.Cu")
track("5V_PORT",[RN,(26.0,43.35),(24.3,45.05),ISNV],0.15,"In2.Cu")
# Remaining stage ties: U36, C351, C321, R310
u36=pinxy("U36","2"); track("GND",[u36,(26.65,u36[1])],0.25); via("GND",26.65,u36[1])
u5=pinxy("U36","5"); c51=pinxy("C351","1"); c52=pinxy("C351","2")
track("3V3",[u5,c51],0.25); track("3V3",[u5,(u5[0],36.0),(pinxy("C334","1")[0],36.0-(u5[0]-pinxy("C334","1")[0])),pinxy("C334","1")],0.25)
track("GND",[c52,(c52[0],35.95)],0.25); via("GND",c52[0],35.95)
c1,c2=pinxy("C321","1"),pinxy("C321","2")
track("5V_PORT",[c1,(33.36,c1[1]),(33.68,c1[1]+0.32)],0.25); track("GND",[c2,(31.85,c2[1])],0.25); via("GND",31.85,c2[1])
r10=pinxy("R310","1"); v3=(24.55,r10[1]+(r10[0]-24.55)); track("3V3",[r10,v3],0.2); via("3V3",*v3); track("3V3",[v3,(24.55,62.2)],0.2,"In2.Cu")
# The ISN vias must not join the L4 5V_PORT plane, or load current would share the sense path
for n_,c_ in (("RN",RN),("ISN",ISNV)):
    o.append(keep("ISN antipad "+n_,["In3.Cu"],[(c_[0]-0.45,c_[1]-0.45),(c_[0]+0.45,c_[1]-0.45),(c_[0]+0.45,c_[1]+0.45),(c_[0]-0.45,c_[1]+0.45)]))
# Representative high-speed escape: USB3_A1_RX, J4 to its ESD channel, 90 ohm class on F.Cu over L2. For review before the rest is routed
SSW=0.1524
# On past U25 to U7. Straight over lands 7 and 6, which the schematic ties to this pair (symbol variant TPD4E02B04_FT, U25 only)
def offset_path(pts,d):
    """Miter-joined parallel path, d to the left of travel."""
    out=[]
    for i,p_ in enumerate(pts):
        a_=pts[i-1] if i else p_; b_=pts[i+1] if i<len(pts)-1 else p_
        def nrm(u,v):
            L=math.hypot(v[0]-u[0],v[1]-u[1]); return (-(v[1]-u[1])/L,(v[0]-u[0])/L)
        if i==0: n=nrm(p_,b_); out.append((p_[0]+d*n[0],p_[1]+d*n[1]))
        elif i==len(pts)-1: n=nrm(a_,p_); out.append((p_[0]+d*n[0],p_[1]+d*n[1]))
        else:
            n1,n2=nrm(a_,p_),nrm(p_,b_); m_=(n1[0]+n2[0],n1[1]+n2[1]); k_=d/(1+n1[0]*n2[0]+n1[1]*n2[1]); out.append((p_[0]+k_*m_[0],p_[1]+k_*m_[1]))
    return out
H=0.15875
# J4 lands converge symmetrically to x=87, the pair turns as a pair, crosses U25's lands 4/7 and 5/6 straight, and runs on to U7
BRK=[(87.0,83.1),(87.0,82.9),(86.6,82.5),(82.9,82.5),(82.5,82.1),(82.5,81.95)]
RUN=[(82.5,80.35),(82.5,77.9),(80.0,75.4),(80.0,70.6),(76.6,67.2),(76.6,66.9)]
bP,bN,rP,rN=offset_path(BRK,-H),offset_path(BRK,H),offset_path(RUN,-H),offset_path(RUN,H)
track("/USB3_A1_RX_P",[(86.0,84.2),(86.0,bP[0][1]+bP[0][0]-86.0)]+bP+[(82.25,81.95-(bP[-1][0]-82.25)),(82.25,80.35+(rP[0][0]-82.25))]+rP+[(76.4,rP[-1][1]-(rP[-1][0]-76.4)),(76.4,66.2)],SSW)
track("/USB3_A1_RX_N",[(88.0,84.2),(88.0,bN[0][1]+88.0-bN[0][0])]+bN+[(82.75,81.95-(82.75-bN[-1][0])),(82.75,80.35+(82.75-rN[0][0]))]+rN+[(76.8,rN[-1][1]-(76.8-rN[-1][0])),(76.8,66.2)],SSW)
o.append("(embedded_fonts no)"); o.append(")")
open(sys.argv[2],"w").write("\n".join(o)+"\n")
# Placement report for the review
rep={r:dict(x=round(c["x"],2),y=round(c["y"],2),rot=c["rot"],side=c["side"]) for r,c in COMPS.items()}
json.dump(rep,open(os.path.join(HERE,"placement.json"),"w"),indent=0)
def side_of(ref,num):
    c=COMPS[ref]; x,y=pinxy(ref,num); return f"{x-c['x']:+.1f},{y-c['y']:+.1f}"
# High-speed distances, pad to pad, for the review
def dist(a,pa,b,pb):
    x0,y0=pinxy(a,pa);x1,y1=pinxy(b,pb); return abs(x1-x0)+abs(y1-y0)
ROUTES=[("U7 to J2 via U4","U7","14","U4","6",dict(next=("U4","17","J2","A2"))),("U7 to J3 via U5","U7","27","U5","6",dict(next=("U5","17","J3","A2"))),("U7 to J4","U7","36","J4","9",{}),("U7 to J5","U7","83","J5","9",{}),("U7 to U8","U7","7","U8","16",{}),("U8 to J7","U8","1","J7","11",{}),("U7 to U13","U7","91","U13","8",{}),("U13 to J1","U13","9","J1","A2",{}),("U13 to U9","U13","40","U9","13",{}),("U9 to J6","U9","2","J6","10",{})]
print("route, Manhattan mm, inches")
for nm,a,pa,b,pb,ex in ROUTES:
    d=dist(a,pa,b,pb)
    if "next" in ex: n=ex["next"]; d+=dist(*n)
    print(f"  {nm}: {d:.1f} mm, {d/25.4:.2f} in")
print("placed",len(COMPS),"F",sum(c["side"]=="F" for c in COMPS.values()),"B",sum(c["side"]=="B" for c in COMPS.values()),"rot",{k:COMPS[k]["rot"] for k in("U7","U13","U9","U2","U34","U39","U8","U4","U5","U35","U10","U11")})
