#!/usr/bin/env python3
"""Draws Sheet 1 (power_input) and Sheet 2 (pd_controller) as KiCad schematics into a staging folder.
Parts, nets and part numbers come from ../netlists/gen_netlist.py, so the drawing cannot drift from the checked netlist.
Usage: gen_schematic.py <output folder>"""
import os, re, sys, uuid, runpy, contextlib, io
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()):
    NL=runpy.run_path(os.path.join(HERE,"..","netlists","gen_netlist.py"))
os.chdir(HERE)
comps={c["ref"]:c for c in NL["comps"]}; HIER=NL["HIER"]; S1,S2=NL["S1"],NL["S2"]
STD="/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
NS=uuid.UUID("c1f4d7e2-9b0a-4e77-8a55-6e2f3a10b777")
ROOT_UUID="a68a2190-19b2-4673-91c2-5ffa07a66e8e"
SHEET_UUID={S1:str(uuid.uuid5(NS,S1)),S2:str(uuid.uuid5(NS,S2))}
counter=[0]
def nu():
    counter[0]+=1; return str(uuid.uuid5(NS,f"item{counter[0]}"))
r2=lambda v:round(v+0.0,2)

# ---------- library access ----------
def block(t,i):
    d=0;j=i
    while True:
        c=t[j]
        if c=='"':
            j+=1
            while t[j]!='"':
                j+=2 if t[j]=='\\' else 1
        elif c=='(':d+=1
        elif c==')':
            d-=1
            if d==0: return t[i:j+1]
        j+=1
LIBTXT={}
def libtext(lib):
    if lib not in LIBTXT:
        p=os.path.join(ROOT,"lib",lib+".kicad_sym") if lib.startswith("usb-c-hub") else f"{STD}/{lib}.kicad_sym"
        LIBTXT[lib]=open(p).read()
    return LIBTXT[lib]
SYM={}
PINRE=re.compile(r'\(pin (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+) ([\d.]+)\)\s*\(length ([\d.]+)\)(.*?)\(name "([^"]*)".*?\(number "([^"]*)"',re.S)
def sym(libid):
    if libid in SYM: return SYM[libid]
    lib,name=libid.split(":"); t=libtext(lib)
    i=t.index(f'(symbol "{name}"'); b=block(t,i)
    pins={}
    for ty,sh,x,y,a,l,mid,nm,num in PINRE.findall(b):
        nums=num.strip("[]").split(",") if num.startswith("[") else [num]
        for n in nums: pins[n]=dict(name=nm,x=float(x),y=float(y),a=int(float(a)),type=ty,hidden="hide yes" in mid)
    emb=b.replace(f'(symbol "{name}"',f'(symbol "{libid}"',1)
    SYM[libid]=dict(pins=pins,embed=emb); return SYM[libid]

# ---------- colours ----------
COL=[(r'^(VBUS|V_HV|LM_DRAIN|SNUB)',(190,30,30)),(r'^(3V3|.*LDO3V3|.*LDO1V8)',(200,110,0)),(r'^5V_PORT',(170,70,120)),(r'^I2C_SYS|.*_I2C2|.*_IRQ',(20,90,190)),
     (r'.*SPI|.*_FL_',(0,130,130)),(r'.*CC[12]',(120,60,170)),(r'^MUX|^DP_',(30,130,60)),(r'^FRS|^SINK_EN|Q[12]_GATE|Q2_DVDT',(190,60,120)),
     (r'.*MON|^PORT_CURRENT|LM_OV|LM_SW',(0,120,170)),(r'^MCU',(90,90,90)),(r'.*ADCIN|.*GPIO|.*DRAIN[12]',(110,90,50)),(r'^LM_',(150,90,40))]
def color(net):
    for pat,c in COL:
        if re.match(pat,net): return c
    return None
def cstr(c,a=1): return f"(color {c[0]} {c[1]} {c[2]} {a})"
RAILS={"V_HV":"usb-c-hub:V_HV","3V3":"usb-c-hub:3V3","5V_PORT":"usb-c-hub:5V_PORT"}

def short(c):
    r,v=c["ref"],c["value"]
    if r[0]=="U" or r[0] in "JQ": 
        return {"U2":"TPS65987DDH","U34":"TPS65987DDH","U35":"LM74720-Q1","U39":"STM32G030F6P6","U42":"W25Q80DV","U43":"W25Q80DV","J8":"USB-C charger input","J9":"Debug pads","U55":"TPD4E05U06","Q1":"BSC010N04LS6","Q2":"BSC010N04LS6"}[r]
    if r in("D101","D201"): return "TVS2200"
    if r=="D103": return "18V"
    if r=="F1": return "7A"
    if r=="L101": return "100uH"
    m=re.match(r"([\d.]+) (nF|uF|pF|kOhm|Ohm|MOhm) ?(\d+V)?",v)
    val,u,volt=m.groups()
    if u in("nF","uF","pF"): return f"{val}{u[0]}F {volt}"
    return {"kOhm":f"{val}k","Ohm":f"{val}R","MOhm":f"{val}M"}[u]

def schsym(c):
    r,v=c["ref"],c["value"]
    if r[0]=="R": return "Device:R_Small_US"
    if "tantalum" in v: return "Device:C_Polarized_Small_US"
    if r[0]=="C": return "Device:C_Small"
    if r[0]=="L": return "Device:L_Small"
    if r=="F1": return "Device:Fuse_Small"
    if r=="D103": return "Device:D_Zener_Small"
    return c["sym"]
def xform(p,X,Y,rot):
    th={0:(1,0),90:(0,1),180:(-1,0),270:(0,-1)}[rot]
    x=p["x"]*th[0]-p["y"]*th[1]; y=p["x"]*th[1]+p["y"]*th[0]
    return (r2(X+x),r2(Y-y))
def outward(p,rot):
    a=(p["a"]+180+rot)%360   # direction from pin end away from the body (y-up degrees)
    return {0:(1,0),90:(0,-1),180:(-1,0),270:(0,1)}[a]

class Sheet:
    def __init__(s,name,paper,title):
        s.name,s.paper,s.title=name,paper,title; s.items=[]; s.used=set(); s.pl={}; s.mir={}; s.pwr=0; s.path=f"/{ROOT_UUID}/{SHEET_UUID[name]}" if name!="root" else f"/{ROOT_UUID}"
    def wire(s,a,b,net=None):
        if a==b: return
        c=color(net) if net else None
        st=f"(stroke (width 0) (type default){' '+cstr(c) if c else ''})"
        s.items.append(f'  (wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) {st} (uuid "{nu()}"))')
    def path_(s,pts,net=None):
        for a,b in zip(pts,pts[1:]): s.wire(a,b,net)
    def junction(s,p): s.items.append(f'  (junction (at {p[0]} {p[1]}) (diameter 0) (color 0 0 0 0) (uuid "{nu()}"))')
    def nc(s,p): s.items.append(f'  (no_connect (at {p[0]} {p[1]}) (uuid "{nu()}"))')
    def text(s,t,x,y,size=2.0,bold=True,c=(60,60,60)):
        b=" (bold yes)" if bold else ""
        s.items.append(f'  (text "{t}" (exclude_from_sim yes) (at {x} {y} 0) (effects (font (size {size} {size}){b} {cstr(c)}) (justify left bottom)) (uuid "{nu()}"))')
    def box(s,x0,y0,x1,y1,t,c=(120,130,150)):
        s.items.append(f'  (rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.2) (type dash) {cstr(c)}) (fill (type none)) (uuid "{nu()}"))')
        s.text(t,x0+1.27,y0+3.0,c=c)
    def label(s,p,net,d):
        c=color(net); col=f" {cstr(c)}" if c else ""
        ang,j={(-1,0):(180,"right"),(1,0):(0,"left"),(0,-1):(90,"left"),(0,1):(270,"right")}[d]
        s.items.append(f'  (label "{net}" (at {p[0]} {p[1]} {ang}) (effects (font (size 1.27 1.27){col}) (justify {j} bottom)) (uuid "{nu()}"))')
    def hier(s,p,net,d,shape="bidirectional"):
        c=color(net); col=f" {cstr(c)}" if c else ""
        ang,j={(-1,0):(180,"right"),(1,0):(0,"left"),(0,-1):(90,"left"),(0,1):(270,"right")}[d]
        s.items.append(f'  (hierarchical_label "{net}" (shape {shape}) (at {p[0]} {p[1]} {ang}) (effects (font (size 1.27 1.27){col}) (justify {j})) (uuid "{nu()}"))')
    def power(s,libid,net,p):
        s.used.add(libid); sym(libid); s.pwr+=1
        ref=f"#PWR{SEQ[0]:04d}"; SEQ[0]+=1
        down=libid=="power:GND"; flag=libid=="power:PWR_FLAG"
        vy=p[1]+(3.3 if down else -3.3 if not flag else -3.0)
        s.items.append(f'''  (symbol (lib_id "{libid}") (at {p[0]} {p[1]} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no) (uuid "{nu()}")
    (property "Reference" "{ref}" (at {p[0]} {p[1]-5} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Value" "{net}" (at {p[0]} {r2(vy)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at {p[0]} {p[1]} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at {p[0]} {p[1]} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (instances (project "usb-c-hub" (path "{s.path}" (reference "{ref}") (unit 1)))))''')
    def flag(s,p): s.power("power:PWR_FLAG","PWR_FLAG",p)
    def place(s,ref,X,Y,rot=0,txt=None,mirror=None):
        c=comps[ref]; lid=schsym(c); sy=sym(lid); s.used.add(lid)
        if mirror: s.mir[ref]=mirror
        mx=f" (mirror {mirror})" if mirror else ""
        dnp="yes" if c.get("dnp") else "no"; inbom="no" if c.get("dnp") else "yes"
        tx=txt or (X+1.91,Y-1.27,X+1.91,Y+1.27)
        fa={0:0,180:0,90:90,270:90}[rot]; fj={0:"(justify left)",180:"(justify right)",90:"(justify right)",270:"(justify left)"}[rot]
        if rot==180: fj="(justify right)"
        s.items.append(f'''  (symbol (lib_id "{lid}") (at {X} {Y} {rot}){mx} (unit 1) (exclude_from_sim no) (in_bom {inbom}) (on_board yes) (dnp {dnp}) (uuid "{str(uuid.uuid5(NS,ref))}")
    (property "Reference" "{ref}" (at {r2(tx[0])} {r2(tx[1])} {fa}) (effects (font (size 1.27 1.27)) {fj}))
    (property "Value" "{short(c)}" (at {r2(tx[2])} {r2(tx[3])} {fa}) (effects (font (size 1.27 1.27)) {fj}))
    (property "Footprint" "{c['fp']}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Datasheet" "" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Description" "{c['value']}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "MPN" "{c['mpn']}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "Manufacturer" "{NL['mfr'](c['mpn'])}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (property "LCSC" "{c['fab']}" (at {X} {Y} 0) (effects (font (size 1.27 1.27)) (hide yes)))
    (instances (project "usb-c-hub" (path "{s.path}" (reference "{ref}") (unit 1)))))''')
        s.pl[ref]=(X,Y,rot,lid)
    def pinpos(s,ref,num):
        X,Y,rot,lid=s.pl[ref]; q=xform(sym(lid)["pins"][num],X,Y,rot)
        return (q[0],r2(2*Y-q[1])) if s.mir.get(ref)=="x" else q
    def pinout(s,ref,num):
        X,Y,rot,lid=s.pl[ref]; return outward(sym(lid)["pins"][num],rot)
    def net(s,ref,num):
        pins=comps[ref]["pins"]
        fp=NETPIN(ref,num)
        return fp
    def attach(s,p,net,d):
        """Connect a wire end to its net: rail symbol, ground, hierarchical label or local label."""
        if net=="GND": s.power("power:GND","GND",p)
        elif net in RAILS: s.power(RAILS[net],net,p)
        elif net in HIER[s.name]: s.hier(p,net,d)
        else: s.label(p,net,d)
    def auto(s,ref,skip=(),stub=2.54,railstub=None):
        """Stub every pin of a part and attach its net. Adjacent pins on the same net share one attachment."""
        X,Y,rot,lid=s.pl[ref]; pins=sym(lid)["pins"]
        groups={}
        for n,p in pins.items():
            if n in skip: continue
            pos=xform(p,X,Y,rot); groups.setdefault(pos,[]).append(n)
        sides={}
        for pos,ns in groups.items():
            d=outward(pins[ns[0]],rot); sides.setdefault(d,[]).append((pos,ns))
        for d,lst in sides.items():
            lst.sort(key=lambda e:(e[0][0],e[0][1]))
            run=[]
            def flush():
                if not run: return
                net=run[0][2]
                ln=stub
                if net=="GND" and d==(0,-1): ln=5.08
                if net=="GND" and d in((1,0),(-1,0)): ln=17.78
                ends=[]
                for pos,ns,_ in run:
                    e=(r2(pos[0]+d[0]*ln),r2(pos[1]+d[1]*ln)); s.wire(pos,e,net); ends.append(e)
                if net=="GND" and d==(0,-1):
                    if len(ends)>1:
                        m=(r2((ends[0][0]+ends[-1][0])/2),ends[0][1])
                        pts=sorted(ends+[m]); s.path_(pts,net); s.junction(m)
                        for e in ends[1:-1]: s.junction(e)
                    else:
                        m=(r2(ends[0][0]+2.54),ends[0][1]); s.wire(ends[0],m,net)
                    s.power("power:GND","GND",m)
                else:
                    s.path_(ends,net)
                    for e in ends[1:-1]: s.junction(e)
                    s.attach(ends[0],net,d)
                run.clear()
            for pos,ns in lst:
                nets={NETPIN(ref,n) for n in ns}
                if len(nets)!=1: raise SystemExit(f"{ref} stacked pins differ {ns} {nets}")
                net=nets.pop()
                if net=="NC":
                    flush(); s.nc(pos); continue
                if run and (run[-1][2]!=net): flush()
                run.append((pos,ns,net))
            flush()
    def chain(s,x,y0,net,parts,up=False):
        """Two-pin parts in a vertical line from (x,y0). Each entry is a ref or (ref,rot). Ends on a GND, rail or label."""
        y=y0; cur=net
        for k,e in enumerate(parts):
            ref,rot,txt=(tuple(e)+(None,None))[:3] if isinstance(e,tuple) else (e,None,None)
            cy=r2(y-2.54) if up else r2(y+2.54)
            if rot is None and txt is None: t,b=s.vplace(ref,x,cy)
            else:
                # txt: distance the text is pushed up from its usual place beside the part
                tt=(r2(x+1.91),r2(cy-1.27-(txt or 0)),r2(x+1.91),r2(cy+1.27-(txt or 0)))
                s.place(ref,x,cy,rot or 0,txt=tt); t,b=s.vpins(ref)
            near,far=(b,t) if up else (t,b)
            if NETPIN(ref,near)!=cur: raise SystemExit(f"chain {ref}: {NETPIN(ref,near)} is not {cur}")
            cur=NETPIN(ref,far); y=s.pinpos(ref,far)[1]
            if k<len(parts)-1 and (NODECOUNT[(s.name,cur)]>2 or cur in HIER[s.name]):
                pm=(x,y); e2=(r2(x-2.54),y); s.wire(pm,e2,cur); s.junction(pm); s.attach(e2,cur,(-1,0))
        d=(0,-1) if up else (0,1)
        if cur=="GND": s.power("power:GND","GND",(x,y))
        elif cur in RAILS: s.power(RAILS[cur],cur,(x,y))
        else: s.attach((x,y),cur,d)
    def branch(s,ref,pin,cols,label=True,net=None,extra=()):
        """Side pin wired straight out to its parts. cols: [(distance from pin, parts above, parts below)]. extra: same-net pins joined at the stub."""
        p=s.pinpos(ref,pin); d=s.pinout(ref,pin); net=net or NETPIN(ref,pin)
        xs=[r2(p[0]+d[0]*c[0]) for c in cols]; far=xs[-1] if abs(xs[-1]-p[0])>=abs(xs[0]-p[0]) else xs[0]
        s.wire(p,(far,p[1]),net)
        for x,c in zip(xs,cols):
            if x!=far or (c[1] and c[2]): s.junction((x,p[1]))
            if c[1]: s.chain(x,p[1],net,c[1],up=True)
            if c[2]: s.chain(x,p[1],net,c[2])
        st=r2(p[0]+d[0]*2.54)
        for n in extra:
            q=s.pinpos(ref,n); s.wire(q,(st,q[1]),net); s.wire((st,q[1]),(st,p[1]),net); s.junction((st,p[1]))
        if label: s.attach((st,p[1]),net,d)
    def bridge(s,ref,pa,pb,part,dist,extra=(),labels=True):
        """Capacitor between two side pins exactly one part-length apart, drawn across their stubs. Text sits between the wires."""
        a,b_=s.pinpos(ref,pa),s.pinpos(ref,pb); d=s.pinout(ref,pa); x=r2(a[0]+d[0]*dist); na,nb=NETPIN(ref,pa),NETPIN(ref,pb)
        tx=r2(x-11.43)
        s.place(part,x,r2(a[1]+2.54),0,txt=(tx,r2(a[1]+2.0),tx,r2(a[1]+4.3)))
        t,bo=s.vpins(part); assert NETPIN(part,t)==na and NETPIN(part,bo)==nb and s.pinpos(part,bo)[1]==b_[1],(part,t,bo,na,nb)
        s.wire(a,(x,a[1]),na); s.wire(b_,(x,b_[1]),nb)
        for n in extra:
            q=s.pinpos(ref,n); st=r2(q[0]+d[0]*2.54); s.wire(q,(st,q[1]),nb); s.wire((st,q[1]),(st,b_[1]),nb); s.junction((st,b_[1]))
        if labels:
            e=(r2(x+d[0]*2.54),b_[1]); s.wire((x,b_[1]),e,nb); s.junction((x,b_[1])); s.attach(e,nb,d)
            e=(x,r2(a[1]-2.54)); s.wire((x,a[1]),e,na); s.junction((x,a[1])); s.attach(e,na,(0,-1))
    def top_caps(s,ref,pins,net,caps,side=1,rise=10.16,first=5.08,pitch=13.97,flag=False,attach=True):
        """Decoupling drawn off the pin: pin up to a short rail, capacitors hanging from it, one downward GND."""
        pts=[s.pinpos(ref,n) for n in pins]
        for n in pins:
            if s.pinout(ref,n)!=(0,-1): raise SystemExit(f"{ref}.{n} is not a top pin")
        y=r2(min(q[1] for q in pts)-rise)
        for q in pts: s.wire(q,(q[0],y),net)
        anchor=pts[0] if side>0 else pts[-1]
        off=first if side>0 else pitch
        anchor=max(pts) if side>0 else min(pts)
        cx=[r2(anchor[0]+side*(off+k*pitch)) for k in range(len(caps))]
        xs=sorted({q[0] for q in pts}|set(cx))
        for a,b in zip(xs,xs[1:]): s.wire((a,y),(b,y),net)
        for x in xs[1:-1]: s.junction((x,y))
        bots=[]
        for cap,x in zip(caps,cx):
            t,b=s.vplace(cap,x,r2(y+2.54)); assert NETPIN(cap,t)==net,(cap,t,net)
            bots.append(s.pinpos(cap,b))
        bots.sort()
        for a,b in zip(bots,bots[1:]): s.wire(a,b,"GND")
        for q in bots[1:-1]: s.junction(q)
        s.power("power:GND","GND",bots[0])
        if attach: s.attach((pts[0][0],y),net,(0,-1))
        if flag:
            e=(cx[-1],r2(y-2.54)); s.wire((cx[-1],y),e,net); s.flag(e)
        return y
    def hang(s,ref,pin,net,part,dist=5.08):
        """Two-pin part straight off a side pin, other end to a downward GND."""
        p=s.pinpos(ref,pin); d=s.pinout(ref,pin); e=(r2(p[0]+d[0]*dist),p[1]); s.wire(p,e,net)
        t,b=s.vplace(part,e[0],r2(e[1]+2.54)); assert NETPIN(part,t)==net,(part,t,net)
        s.power("power:GND","GND",s.pinpos(part,b)); s.label((r2(p[0]+d[0]*2.54),p[1]),net,d)
    def vpins(s,ref):
        """top, bottom pin numbers of a vertically placed 2-pin part"""
        X,Y,rot,lid=s.pl[ref]; pins=sym(lid)["pins"]
        ns=sorted(pins,key=lambda n:xform(pins[n],X,Y,rot)[1]); return ns[0],ns[-1]
    def vplace(s,ref,x,y):
        """Place a 2-pin part vertically with the more supply-like net on top."""
        c=comps[ref]; lid=schsym(c); pins=sym(lid)["pins"]
        a,b=sorted(pins)[:2]
        na,nb=NETPIN(ref,a),NETPIN(ref,b)
        rot=0
        if ref=="D103": rot=90
        elif ref in ("D101","D201"): rot=0
        else:
            supply=lambda n:n in RAILS or "LDO3V3" in n or n.startswith(("VBUS","LM_DRAIN"))
            if not ("tantalum" in c["value"]):
                if (supply(nb) and not supply(na)) or na=="GND": rot=180
        s.place(ref,x,y,rot)
        return s.vpins(ref)
    def bank(s,refs,x,y,pitch=12.7,bus=None):
        """Row of vertical two-pin parts. Adjacent equal top or bottom nets are joined with one attachment.
        Tuples are series chains, drawn top to bottom. None leaves a gap column."""
        cols=[]
        for i,item in enumerate(refs):
            if item is None:
                cols.append(None); continue
            cx=r2(x+i*pitch)
            chain=item if isinstance(item,tuple) else (item,)
            yy=y; top=None; prevb=None
            for k,ref in enumerate(chain):
                t,b=s.vplace(ref,cx,yy)
                nt,nb=NETPIN(ref,t),NETPIN(ref,b)
                if k==0: top=(s.pinpos(ref,t),nt)
                else:
                    if nt!=prevb[1]: raise SystemExit(f"chain mismatch {chain} {nt} {prevb}")
                    if NODECOUNT[(s.name,nt)]>2 or nt in HIER[s.name]:
                        pm=s.pinpos(ref,t); e=(r2(pm[0]-2.54),pm[1]); s.wire(pm,e,nt); s.junction(pm); s.attach(e,nt,(-1,0))
                prevb=(s.pinpos(ref,b),nb); yy=r2(yy+5.08)
            cols.append((top,prevb))
        for side in (0,1):
            run=[]
            def flush():
                if not run: return
                d=(0,-1) if side==0 else (0,1)
                net=run[0][1]
                if side==0 and bus is not None and net==bus[0]:
                    for p,_ in run: s.wire(p,(p[0],bus[1]),net)
                    run.clear(); return
                yend=r2(max(p[1] for p,_ in run)+2.54) if side==1 else r2(min(p[1] for p,_ in run)-2.54)
                ends=[]
                for p,_ in run:
                    e=(p[0],yend); s.wire(p,e,net); ends.append(e)
                s.path_(ends,net)
                for e in ends[1:-1]: s.junction(e)
                s.attach(ends[0],net,d)
                run.clear()
            for col in cols:
                if col is None:
                    flush(); continue
                pt,net=col[side]
                if run and run[-1][1]!=net: flush()
                run.append((pt,net))
            flush()
    def write(s,extra="",uuid_=None):
        embeds="\n".join("    "+sym(l)["embed"].replace("\n","\n    ") for l in sorted(s.used))
        o=f'(kicad_sch\n  (version 20260306)\n  (generator "eeschema")\n  (generator_version "10.0")\n  (uuid {uuid_})\n  (paper "{s.paper}")\n'
        o+=f'  (title_block (title "{s.title}") (company "") (rev "A") (comment 1 "Generated by docs/schematic/gen_schematic.py from the checked netlist"))\n'
        o+=f'  (lib_symbols\n{embeds}\n  )\n'+"\n".join(s.items)+"\n"+extra+'  (embedded_fonts no)\n)\n'
        return o

SEQ=[1]
PAD_ALIAS={"Q1":lambda p:p,"Q2":lambda p:p}
def NETPIN(ref,num):
    c=comps[ref]
    if ref=="J8": num="S" if num=="SH" else num
    if ref in("Q1","Q2") and num=="5": num="5"
    if ref=="D103": num={"1":"K","2":"A"}[num]
    return c["pins"][num][1]
NODECOUNT={}
for c in comps.values():
    for p,(n,net) in c["pins"].items():
        NODECOUNT[(c["sheet"],net)]=NODECOUNT.get((c["sheet"],net),0)+1

# ================== Sheet 1: power_input ==================
# Inline path along BUS: J8, filter, F1, Q1, LM_DRAIN, Q2, V_HV. U35 sits under the FETs with straight wires up to them.
A=Sheet(S1,"A3","Sheet 1: power_input")
BUS=35.56
JY=r2(BUS+25.4)
A.place("J8",33.02,JY,0,txt=(17.78,r2(BUS-7.62),17.78,r2(BUS-5.08)))
J8V=A.pinpos("J8","A4")
assert J8V[1]==BUS, J8V
A.auto("J8",skip=("A4","A9","B4","B9"))
FP=13.97
FX=[r2(68.58+i*FP) for i in range(8)]
A.bank(["C101","C102","C103","C104","C105",("C106","R101"),"D101","R107"],68.58,r2(BUS+7.62),pitch=FP,bus=("VBUS_CHG",BUS))
XSPLIT=r2(FX[-1]+8.89)
F1X=r2(FX[-1]+17.78)
A.place("F1",F1X,BUS,0,txt=(F1X-2.54,BUS-3.81,F1X-2.54,BUS+3.81))
F1a,F1b=A.pinpos("F1","1"),A.pinpos("F1","2")
TAP=58.42
A.path_([J8V,(TAP,BUS)]+[(x,BUS) for x in FX]+[F1a],"VBUS_CHG")
A.junction((TAP,BUS))
for x in FX: A.junction((x,BUS))
top=(TAP,r2(BUS-5.08)); A.wire((TAP,BUS),top,"VBUS_CHG"); A.flag(top); A.hier(top,"VBUS_CHG",(-1,0))
CX=r2(F1b[0]+12.7)
A.bank(["C107"],CX,r2(BUS+7.62),bus=("VBUS_CHG_F",BUS))
top=(CX,r2(BUS-5.08)); A.wire((CX,BUS),top,"VBUS_CHG_F"); A.label(top,"VBUS_CHG_F",(-1,0))
A.place("U55",114.3,88.9,0,txt=(104.14,77.47,115.57,77.47)); A.auto("U55")
# --- U35 and the FETs
UX=231.14; PINY=r2(BUS+22.86); UY=r2(PINY+20.32); RUN=r2(PINY-2.54)
A.place("U35",UX,UY,0,txt=(r2(UX-20.32),r2(UY+15.24),r2(UX-20.32),r2(UY+12.7)))
Q1X=r2(UX-5.08); Q2X=r2(UX+15.24); QY=r2(BUS+2.54)
A.place("Q1",Q1X,QY,270,txt=(Q1X-15.24,BUS-6.35,Q1X-15.24,BUS-3.81),mirror="x")
A.place("Q2",Q2X,QY,90,txt=(Q2X-3.81,BUS-6.35,Q2X-3.81,BUS-3.81))
Q1s,Q1d,Q1g=A.pinpos("Q1","1"),A.pinpos("Q1","5"),A.pinpos("Q1","4")
Q2s,Q2d,Q2g=A.pinpos("Q2","1"),A.pinpos("Q2","5"),A.pinpos("Q2","4")
assert Q1s[1]==BUS and Q1d[1]==BUS and Q2d[1]==BUS and Q2s[1]==BUS,(Q1s,Q1d,Q2d,Q2s)
pA,pV,pG,pVS,pC,pPD=[A.pinpos("U35",n) for n in ("2","3","1","11","12","8")]
assert pG[0]==Q1g[0] and pPD[0]==Q2g[0],(pG,Q1g,pPD,Q2g)
# Gates: straight down from each FET to its U35 pin
A.wire(Q1g,pG,"Q1_GATE")
A.wire(Q2g,pPD,"Q2_GATE")
# Source sense: A and VSNS up to the filtered bus
A.path_([pA,(pA[0],RUN),(pV[0],RUN)],"VBUS_CHG_F"); A.path_([pV,(pV[0],RUN),(pV[0],BUS)],"VBUS_CHG_F"); A.junction((pV[0],RUN))
A.path_([F1b,(CX,BUS),(pV[0],BUS),Q1s],"VBUS_CHG_F"); A.junction((CX,BUS)); A.junction((pV[0],BUS))
# Common drain: VS and C up to LM_DRAIN
DRX=pVS[0]
A.path_([pC,(pC[0],RUN),(DRX,RUN)],"LM_DRAIN"); A.path_([pVS,(DRX,RUN),(DRX,BUS)],"LM_DRAIN"); A.junction((DRX,RUN))
A.label((pC[0],RUN),"LM_DRAIN",(0,-1))
A.path_([Q1d,(DRX,BUS),Q2d],"LM_DRAIN"); A.junction((DRX,BUS))
top=(DRX,r2(BUS-5.08)); A.wire((DRX,BUS),top,"LM_DRAIN"); A.flag(top)
lq=(Q1g[0],r2(Q1g[1]+5.08)); A.label(lq,"Q1_GATE",(-1,0))
# Q2 gate clamp and dV/dt network, hung off the gate wire
ZX=r2(UX+27.94); RX=r2(UX+38.1); GY=r2(BUS+10.16)
A.place("D103",ZX,r2(GY-2.54),90,txt=(ZX+1.91,r2(GY-3.81),ZX+1.91,r2(GY-1.27)))
t_,b_=A.vpins("D103"); assert NETPIN("D103",t_)=="V_HV" and NETPIN("D103",b_)=="Q2_GATE"
A.place("R105",RX,r2(GY+2.54),0); A.place("C109",RX,r2(GY+7.62),0)
A.path_([(Q2g[0],GY),(ZX,GY),(RX,GY)],"Q2_GATE"); A.junction((Q2g[0],GY)); A.junction((ZX,GY))
A.label((r2(Q2g[0]+2.54),GY),"Q2_GATE",(0,1))
m=A.pinpos("R105","2"); e=(r2(m[0]-2.54),m[1]); A.wire(m,e,"Q2_DVDT"); A.junction(m); A.label(e,"Q2_DVDT",(-1,0))
A.power("power:GND","GND",A.pinpos("C109","2"))
# V_HV bulk
HX=r2(UX+53.34); H=[HX,r2(HX+13.97),r2(HX+27.94)]
A.bank(["C110","C111","C112"],HX,r2(BUS+7.62),pitch=13.97,bus=("V_HV",BUS))
A.path_([Q2s,(ZX,BUS)]+[(x,BUS) for x in H],"V_HV"); A.wire((ZX,BUS),A.pinpos("D103",t_),"V_HV")
A.junction((ZX,BUS)); A.junction((H[0],BUS)); A.junction((H[1],BUS))
top=(H[0],r2(BUS-5.08)); A.wire((H[0],BUS),top,"V_HV"); A.power(RAILS["V_HV"],"V_HV",top)
top=(H[1],r2(BUS-5.08)); A.wire((H[1],BUS),top,"V_HV"); A.flag(top)
# Ladder against SW and OV
pS,pO=A.pinpos("U35","4"),A.pinpos("U35","5")
LX_=r2(pS[0]-10.16)
A.place("R102",LX_,r2(pS[1]+2.54),0); A.place("R106",LX_,r2(pS[1]+7.62),0); A.place("R103",LX_,r2(pS[1]+12.7),0)
assert A.pinpos("R106","2")[1]==pO[1],(A.pinpos("R106","2"),pO)
A.wire(pS,(LX_,pS[1]),"LM_SW"); A.wire(pO,(LX_,pO[1]),"LM_OV"); A.junction((LX_,pO[1]))
e=(LX_,r2(pS[1]-2.54)); A.wire((LX_,pS[1]),e,"LM_SW"); A.junction((LX_,pS[1])); A.label(e,"LM_SW",(-1,0))
m=A.pinpos("R102","2"); e=(r2(m[0]-2.54),m[1]); A.wire(m,e,"CHG_MON"); A.junction(m); A.hier(e,"CHG_MON",(-1,0))
e=(r2(LX_-2.54),pO[1]); A.wire((LX_,pO[1]),e,"LM_OV"); A.label(e,"LM_OV",(-1,0))
A.power("power:GND","GND",A.pinpos("R103","2"))
# Right side: LX, CAP, EN
pL,pK,pE=A.pinpos("U35","9"),A.pinpos("U35","10"),A.pinpos("U35","6")
C1=r2(pL[0]+5.08); C2=r2(pL[0]+17.78); C3=r2(pL[0]+30.48); TY=r2(pL[1]-5.08)
A.place("L101",C1,r2(TY+2.54),180); A.place("C113",C2,r2(TY+2.54),180); A.place("C108",C3,r2(TY+2.54),0)
assert A.pinpos("L101","2")[1]==TY and A.pinpos("C113","2")[1]==TY and A.pinpos("C108","1")[1]==TY
A.wire(pL,(C1,pL[1]),"LM_LX"); e=(C1,r2(pL[1])); A.label((r2(pL[0]+2.54),pL[1]),"LM_LX",(0,-1))
A.path_([pK,(C2,pK[1]),(C2,pL[1])],"LM_CAP"); A.label((r2(pK[0]+2.54),pK[1]),"LM_CAP",(0,1))
A.path_([(C1,TY),(C2,TY),(C3,TY),(r2(C3+7.62),TY)],"LM_DRAIN"); A.junction((C2,TY)); A.junction((C3,TY)); A.label((r2(C3+7.62),TY),"LM_DRAIN",(1,0))
A.power("power:GND","GND",A.pinpos("C108","2"))
A.place("R104",C1,r2(pE[1]+2.54),0)
A.path_([pE,(C1,pE[1]),(r2(C1+7.62),pE[1])],"SINK_EN"); A.junction((C1,pE[1])); A.hier((r2(C1+7.62),pE[1]),"SINK_EN",(1,0))
A.power("power:GND","GND",A.pinpos("R104","2"))
pg=A.pinpos("U35","7"); e=(pg[0],r2(pg[1]+2.54)); A.wire(pg,e,"GND"); A.power("power:GND","GND",e)
A.nc(A.pinpos("U35","13"))
# Boxes and notes
YB=r2(JY+50.8)
A.box(12.7,12.7,XSPLIT,YB,"J8 charger connector and VBUS filter",(190,30,30))
A.box(r2(XSPLIT+1.27),12.7,r2(H[2]+15.24),r2(UY+48.26),"F1, Q1, Q2 (common drain) to V_HV, under U35 LM74720-Q1 control",(190,60,120))
TX=r2(XSPLIT+3.81)
A.text("Q1 source to charger, Q2 source to V_HV. Reverse block: 0.47 us typ, 0.81 us max.",TX,r2(UY+33.02),1.27,False)
A.text("OV trips at 21.1-24.9 V. CHG_MON = charger voltage x 0.132.",TX,r2(UY+35.56),1.27,False)
A.text("Inrush: 50 uA x 120 uF / 10 nF = 0.6 A.",TX,r2(UY+38.1),1.27,False)
A.text("U35 pad 13 (RTN) must float: no net, no vias, no copper pour.",TX,r2(UY+40.64),1.27,False)

# ================== Sheet 2: pd_controller ==================
B=Sheet(S2,"A2","Sheet 2: pd_controller")
def pdc_block(u,x0,y0,caps,straps,flash,title):
    """caps: VIN, CABLE, LDO1V8, LDO3V3 pair, optional PP_HV; each hangs off its own pin"""
    ux=r2(x0+73.66); uy=r2(y0+81.28)
    B.place(u,ux,uy,0,txt=(ux-45.72,uy+29.21,ux+22.86,uy+29.21))
    skip=("5","25","9","35")+(("11","12","1","2") if caps.get("hv") else ())
    B.auto(u,skip=skip)
    B.top_caps(u,["25"],"5V_PORT",[caps["cable"]])
    B.top_caps(u,["5"],"3V3",[caps["vin"]])
    B.top_caps(u,["35"],NETPIN(u,"35"),[caps["v18"]])
    B.top_caps(u,["9"],NETPIN(u,"9"),caps["v33"])
    if caps.get("hv"): B.top_caps(u,["11","12","1","2"],"V_HV",[caps["hv"]])
    bx=r2(x0+149.86)
    B.bank(caps["cc"],bx,r2(y0+27.94),pitch=13.97)
    B.bank(straps,bx,r2(y0+63.5),pitch=12.7)
    fx=r2(bx+30.48); fy=r2(y0+107.95)
    B.place(flash,fx,fy,0,txt=(fx-10.16,fy-10.16,fx+1.27,fy+10.16))
    B.auto(flash)
    B.box(x0,y0,r2(x0+278),r2(y0+143.51),title)
pdc_block("U2",12.7,12.7,dict(vin="C213",cable="C216",v33=["C214","C217"],v18="C215",hv="C207",cc=["C211","C212"]),
          [("R211","R212"),None,("R213","R214"),"R215","R216","R217","R291","R292","R218"],"U42","U2 TPS65987DDH: laptop port J1 (internal paths)")
pdc_block("U34",12.7,158.75,dict(vin="C233",cable="C236",v33=["C234","C237"],v18="C235",cc=["C231","C232"]),
          [("R231","R232"),None,("R233","R234"),"R235","R236","R237","R293","R294","R238"],"U43","U34 TPS65987DDH: charger port J8 (external path, GPIO16)")
X1=297.18
B.bank(["C201","C202","C203","C204","C205",("C206","R201"),"D201"],X1+7.62,38.1,pitch=13.97)
B.box(r2(X1-2.54),12.7,r2(X1+106.68),60.96,"VBUS_HOST filter (place at J1 on sheet 4)",(190,30,30))
MX=r2(X1+27.94); MY=106.68
B.place("U39",MX,MY,0,txt=(MX+3.81,MY-23.0,MX+3.81,MY+23.0))
B.auto("U39",skip=("4",))
B.top_caps("U39",["4"],"3V3",["C281","C282"],side=-1,rise=7.62)
BX2=r2(X1+73.66)
B.bank(["C283"],BX2,86.36,pitch=13.97)
B.bank([None,"C284","C285",None,("R281","R282")],BX2,116.84,pitch=13.97)
B.bank(["R283","R295","R296","R297","R298","R299"],BX2,151.13,pitch=12.7)
B.place("J9",r2(X1+15.24),157.48,0,txt=(X1+10.16,147.32,X1+10.16,168.91))
B.auto("J9")
B.box(r2(X1-2.54),63.5,r2(X1+153.67),190.5,"U39 STM32G030 housekeeping MCU: I2C master, ADC, FRS trigger",(20,90,190))
B.text("U2 flash default offer must be 5V 1.5A. Firmware writes reg 0x32 and sends SSrC.",X1+1.27,179.07,1.27,False)
B.text("Laptop offer = min(65W, charger - 7W - max(port power x 1.25, 10W)).",X1+1.27,181.61,1.27,False)
B.text("PA3 reads PORT_RAIL_PG. PA7 drives PORT_SHED_N: latch low on a droop or swap, release after a settling timer. R283 keeps ports on before firmware.",X1+1.27,186.69,1.27,False)
B.text("PA2 reads the INA180 on sheet 3 (200 mV/A). PA6 drives U2 GPIO event 57 on a falling edge.",X1+1.27,184.15,1.27,False)

# ================== Root ==================
R=Sheet("root","A3","USB-C hub: sheets 1-2 of 10 drawn")
def sheetblk(name,x,y,w,h,page,left,right):
    o=f'  (sheet (at {x} {y}) (size {w} {h}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes)\n    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid "{SHEET_UUID[name]}")\n'
    o+=f'    (property "Sheetname" "{name}" (at {x} {r2(y-0.7)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
    o+=f'    (property "Sheetfile" "{name}.kicad_sch" (at {x} {r2(y+h+0.6)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
    for i,n in enumerate(left):
        o+=f'    (pin "{n}" bidirectional (at {x} {r2(y+5.08+i*5.08)} 180) (uuid "{nu()}") (effects (font (size 1.27 1.27)) (justify left)))\n'
    for i,n in enumerate(right):
        o+=f'    (pin "{n}" bidirectional (at {r2(x+w)} {r2(y+5.08+i*5.08)} 0) (uuid "{nu()}") (effects (font (size 1.27 1.27)) (justify right)))\n'
    o+=f'    (instances (project "usb-c-hub" (path "/{ROOT_UUID}" (page "{page}"))))\n  )'
    R.items.append(o)
SHARED=["VBUS_CHG","CHG_CC1","CHG_CC2","SINK_EN","CHG_MON"]
PENDING=["VBUS_HOST","HOST_CC1","HOST_CC2","DP_HPD","MUX_FLIP","MUX_CTL0","MUX_CTL1","PORT_CURRENT_SENSE"]
SX,SY=45.72,50.8
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,55.88,3,SHARED,PENDING)
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(PENDING):
    y=r2(SY+5.08+i*5.08); p=(r2(241.3+7.62),y); R.wire((241.3,y),p,n); R.label(p,n,(1,0))
R.text("Sheets 3-10 are not drawn yet. Labels on the right go to sheets 3, 4 and 5.",45.72,121.92,1.5,False)
R.text("Temporary: these flags stand in for sheet 3 until 3V3 and 5V_PORT have real sources.",45.72,127.0,1.5,False)
for k,(lid,net) in enumerate((("usb-c-hub:3V3","3V3"),("usb-c-hub:5V_PORT","5V_PORT"))):
    x=r2(63.5+k*38.1); y=142.24
    R.power(lid,net,(x,y)); R.flag((r2(x+15.24),y)); R.wire((x,y),(r2(x+15.24),y),net)
x=r2(147.32); y=139.7
R.flag((x,y)); R.power("power:GND","GND",(x,r2(y+2.54))); R.wire((x,y),(x,r2(y+2.54)),None)

os.makedirs(OUT,exist_ok=True)
open(os.path.join(OUT,"power_input.kicad_sch"),"w").write(A.write(uuid_=str(uuid.uuid5(NS,"file1"))))
open(os.path.join(OUT,"pd_controller.kicad_sch"),"w").write(B.write(uuid_=str(uuid.uuid5(NS,"file2"))))
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID))
print("sheets written to",OUT,"items",len(A.items),len(B.items),len(R.items))
