#!/usr/bin/env python3
"""Sheet 4 (upstream_port) and the new root. Runs gen_sheet3.py to the same folder, then adds Sheet 4.
Usage: gen_sheet4.py <output folder>"""
import os,sys,re,runpy,uuid,csv,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
sys.argv=["gen_sheet3.py",OUT]
T=runpy.run_path(os.path.join(HERE,"gen_sheet3.py"))
G=T["G"]; Sheet=T["Sheet"]; S1,S2,S3=T["S1"],T["S2"],T["S3"]; S4="upstream_port"; r2=G["r2"]
GND,NC="GND","NC"
comps4=[]
def add(ref,value,mpn,fab,fp,sym,mfr,pins): comps4.append(dict(sheet=S4,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins))
PT="usb-c-hub-ports:"
UR,SA="Uni-Royal","Samsung Electro-Mechanics"
def cap(ref,a,b): add(ref,"100 nF 16V X7R 0402","CL05B104KO5NNNC","C1525","Capacitor_SMD:C_0402_1005Metric","",SA,{"1":("1",a),"2":("2",b)})
def res(ref,val,a,b):
    t={"1M":("1 MOhm 1% 0402","0402WGF1004TCE","C26083"),"2M":("2 MOhm 1% 0402","0402WGF2004TCE","C11512"),"20k":("20 kOhm 1% 0402","0402WGF2002TCE","C25765"),"100k":("100 kOhm 1% 0402","0402WGF1003TCE","C25741")}[val]
    add(ref,t[0],t[1],t[2],"Resistor_SMD:R_0402_1005Metric","",UR,{"1":("1",a),"2":("2",b)})
# ---- J1: same 24-contact Molex part as J8. A2/A3 sit opposite B11/B10, B2/B3 opposite A11/A10
pins={p:("GND",GND) for p in ("A1","A12","B1","B12","SH")}
pins.update({p:("VBUS","VBUS_HOST") for p in ("A4","A9","B4","B9")})
pins.update({"A5":("CC1","HOST_CC1"),"B5":("CC2","HOST_CC2"),"A6":("D+","USB2_UP_P"),"B6":("D+","USB2_UP_P"),"A7":("D-","USB2_UP_N"),"B7":("D-","USB2_UP_N"),"A8":("SBU1","J1_SBU1"),"B8":("SBU2","J1_SBU2"),
 "A2":("TX1+","J1_TX1_P"),"A3":("TX1-","J1_TX1_N"),"B2":("TX2+","J1_TX2_P"),"B3":("TX2-","J1_TX2_N"),"B11":("RX1+","J1_RX1_P"),"B10":("RX1-","J1_RX1_N"),"A11":("RX2+","J1_RX2_P"),"A10":("RX2-","J1_RX2_N")})
add("J1","USB-C receptacle, laptop port","1054500101","C134092","Connector_USB:USB_C_Receptacle_Molex_105450-0101","Connector:USB_C_Receptacle","Molex",pins)
# ---- ESD at the connector, on the connector side of every series part
def esd(ref,kind,nets):
    mpn,fab,val,nm={"02":("TPD4E02B04DQAR","C106794","10 Gbps ESD array",("IO1","IO2","IO3","IO4")),"05":("TPD4E05U06DQAR","C138714","5.5V ESD array",("D1+","D1-","D2+","D2-"))}[kind]
    p={"3":("GND",GND),"8":("GND",GND),"6":("NC",NC),"7":("NC",NC),"9":("NC",NC),"10":("NC",NC)}
    for num,n,net in zip(("1","2","4","5"),nm,nets): p[num]=(n,net)
    add(ref,val,mpn,fab,"Package_SON:USON-10_2.5x1.0mm_P0.5mm",PT+("TPD4E02B04" if kind=="02" else "TPD4E05U06"),"Texas Instruments",p)
esd("U44","02",("J1_TX1_P","J1_TX1_N","J1_RX1_P","J1_RX1_N"))
esd("U45","02",("J1_TX2_P","J1_TX2_N","J1_RX2_P","J1_RX2_N"))
esd("U17","05",("HOST_CC1","HOST_CC2","J1_SBU1","J1_SBU2"))
esd("U18","05",("USB2_UP_P","USB2_UP_N",NC,NC))
# ---- U13 TUSB1064, GPIO mode
add("U13","USB-C DP alt mode redriver and mux","TUSB1064IRNQT","C702365","Package_DFN_QFN:Texas_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm",PT+"TUSB1064","Texas Instruments",{
 "9":("TX1p","U13_TX1_P"),"10":("TX1n","U13_TX1_N"),"12":("RX1p","J1_RX1_P"),"13":("RX1n","J1_RX1_N"),"16":("RX2p","J1_RX2_P"),"15":("RX2n","J1_RX2_N"),"19":("TX2p","U13_TX2_P"),"18":("TX2n","U13_TX2_N"),
 "24":("SBU1","J1_SBU1"),"25":("SBU2","J1_SBU2"),"21":("FLIP/SCL","MUX_FLIP"),"22":("CTL0/SDA","MUX_CTL0"),"23":("CTL1","MUX_CTL1"),"29":("EN","U13_EN"),"32":("HPDIN","DP_HPD"),"17":("I2C_EN",GND),"1":("NC",NC),
 "8":("SSTXp","U13_SSTX_P"),"7":("SSTXn","U13_SSTX_N"),"5":("SSRXp","U13_SSRX_P"),"4":("SSRXn","U13_SSRX_N"),
 "40":("DP0p","U13_DP0_P"),"39":("DP0n","U13_DP0_N"),"37":("DP1p","U13_DP1_P"),"36":("DP1n","U13_DP1_N"),"34":("DP2p",NC),"33":("DP2n",NC),"31":("DP3p",NC),"30":("DP3n",NC),
 "26":("AUXp","U13_AUX_P"),"27":("AUXn","U13_AUX_N"),"14":("EQ1","U13_EQ1"),"11":("EQ0",NC),"3":("SSEQ1","U13_SSEQ1"),"38":("SSEQ0/A0",NC),"2":("DPEQ1","U13_DPEQ1"),"35":("DPEQ0/A1","U13_DPEQ0"),
 "6":("VCC","3V3"),"20":("VCC","3V3"),"28":("VCC","3V3"),"41":("GND",GND)})
# ---- AC coupling, 100 nF, TI's figure 27 arrangement
for ref,a,b in (("C401","J1_TX1_P","U13_TX1_P"),("C402","J1_TX1_N","U13_TX1_N"),("C403","J1_TX2_P","U13_TX2_P"),("C404","J1_TX2_N","U13_TX2_N"),
                ("C405","USB3_UP_TX_P","U13_SSTX_P"),("C406","USB3_UP_TX_N","U13_SSTX_N"),("C407","U13_SSRX_P","USB3_UP_RX_P"),("C408","U13_SSRX_N","USB3_UP_RX_N"),
                ("C409","U13_DP0_P","DP_LANE0_P"),("C410","U13_DP0_N","DP_LANE0_N"),("C411","U13_DP1_P","DP_LANE1_P"),("C412","U13_DP1_N","DP_LANE1_N"),
                ("C413","U13_AUX_P","DP_AUX_P"),("C414","DP_AUX_N","U13_AUX_N")): cap(ref,a,b)
res("R401","1M","3V3","U13_AUX_P"); res("R402","1M","U13_AUX_N",GND)
res("R403","2M","J1_SBU1",GND); res("R404","2M","J1_SBU2",GND)
# Straps: TI's example settings. EQ 6.6 dB, SSEQ 5.1 dB, DPEQ 6.5 dB. R = 20k to ground, F = open
res("R405","20k","U13_EQ1",GND); res("R406","20k","U13_SSEQ1",GND); res("R407","20k","U13_DPEQ1",GND); res("R408","20k","U13_DPEQ0",GND)
for ref in ("C415","C416","C417"): cap(ref,"3V3",GND)
add("C418","10 uF 25V X5R 0603","CL10A106MA8NRNC","C96446","Capacitor_SMD:C_0603_1608Metric","",SA,{"1":("1","3V3"),"2":("2",GND)})
res("R409","100k","3V3","U13_EN"); cap("C419","U13_EN",GND)

# ---------- checks ----------
err=[]
LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
HIER4={"VBUS_HOST":"sheet 2","HOST_CC1":"sheet 2","HOST_CC2":"sheet 2","DP_HPD":"sheet 2, sheet 5","MUX_FLIP":"sheet 2","MUX_CTL0":"sheet 2","MUX_CTL1":"sheet 2",
 "DP_LANE0_P":"sheet 5","DP_LANE0_N":"sheet 5","DP_LANE1_P":"sheet 5","DP_LANE1_N":"sheet 5","DP_AUX_P":"sheet 5","DP_AUX_N":"sheet 5","U13_AUX_P":"sheet 5 (R509, not fitted)","U13_AUX_N":"sheet 5 (R510, not fitted)",
 "USB3_UP_TX_P":"sheet 7","USB3_UP_TX_N":"sheet 7","USB3_UP_RX_P":"sheet 7","USB3_UP_RX_N":"sheet 7","USB2_UP_P":"sheet 7","USB2_UP_N":"sheet 7"}
GLOBALS={"GND","3V3","5V_PORT","V_HV","1V15_CORE","1V2_VIDEO"}
comps=G["comps"]
refs=collections.Counter(x["ref"] for x in comps4)
for k,n in refs.items():
    if n>1 or k in comps: err.append("duplicate ref "+k)
nets=collections.defaultdict(list)
for x in comps4:
    for p,(n,net) in x["pins"].items():
        if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
for net,nd in nets.items():
    if len(nd)<2 and net not in HIER4 and net not in GLOBALS: err.append(f"{net} one node {nd}")
for x in comps4:
    lib,name=x["fp"].split(":"); path=f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
    if not os.path.exists(path): err.append("no footprint "+x["fp"]); continue
    have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
    if set(x["pins"])!=have: err.append(f'{x["ref"]} {x["fp"]}: pins {sorted(set(x["pins"])^have)}')
# ESD must sit on the connector side: every high-speed ESD net also touches J1
for u in ("U44","U45","U17","U18"):
    for p,(n,net) in next(x for x in comps4 if x["ref"]==u)["pins"].items():
        if net not in (GND,NC) and not any(k.startswith("J1.") for k in nets[net]): err.append(f"{u}.{p} {net} is not on a J1 net")
if err: sys.exit("\n".join(err))
# ---------- tables ----------
NLDIR=os.path.join(HERE,"..","netlists")
with open(os.path.join(NLDIR,"sheet4_upstream_port.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
    for x in comps4:
        for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
o=["# Sheet 4: upstream_port connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint |\n|---|---|---|---|---|")
for x in comps4: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} |')
open(os.path.join(NLDIR,"tables_sheet4.md"),"w").write("\n".join(o)+"\n")
# ---------- connect to the drawing engine ----------
for x in comps4: comps[x["ref"]]=x
G["SHEET_UUID"][S4]=str(uuid.uuid5(G["NS"],S4)); G["HIER"][S4]=HIER4
G["LIBTXT"]["usb-c-hub-ports"]=open(os.path.join(ROOT,"lib","usb-c-hub-ports.kicad_sym")).read()
G["COL"][:0]=[(r'^(J1_|U13_(TX|SS[TR]|RX)|USB3_)',(150,70,20)),(r'^(U13_DP[01]_|U13_AUX|DP_LANE|DP_AUX)',(30,130,60)),(r'^USB2_',(20,90,190)),(r'^U13_',(90,90,90))]
for x in comps4:
    for p,(n,net) in x["pins"].items(): G["NODECOUNT"][(S4,net)]=G["NODECOUNT"].get((S4,net),0)+1
_short=G["short"]
SH={"U13":"TUSB1064","U44":"TPD4E02B04","U45":"TPD4E02B04","U17":"TPD4E05U06","U18":"TPD4E05U06","J1":"USB-C laptop port"}
G["short"]=lambda c:SH.get(c["ref"]) or _short(c)
_mfr=G["NL"]["mfr"]; MF={x["mpn"]:x["mfr"] for x in comps4}
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
G["SEQ"][0]=max(G["SEQ"][0],400)

D=Sheet(S4,"A3","Sheet 4: upstream_port")
SS,CTL=(150,70,20),(90,90,90)
# --- J1
D.place("J1",33.02,60.96,0,txt=(17.78,27.94,17.78,30.48))
D.auto("J1")
D.box(12.7,12.7,88.9,110.49,"J1 laptop port, 24 contacts",SS)
# --- ESD
X1,X2=121.92,167.64
D.place("U44",X1,40.64,0,txt=(X1-10.16,29.21,X1+1.27,29.21)); D.auto("U44")
D.place("U45",X2,40.64,0,txt=(X2-10.16,29.21,X2+1.27,29.21)); D.auto("U45")
D.place("U17",X1,76.2,0,txt=(X1-10.16,64.77,X1+1.27,64.77)); D.auto("U17")
D.place("U18",X2,76.2,0,txt=(X2-10.16,64.77,X2+1.27,64.77)); D.auto("U18")
D.box(91.44,12.7,185.42,110.49,"ESD at J1, before any series part or via",(190,60,120))
D.text("U44, U45: 3.6 V, 0.25 pF, SuperSpeed only.",93.98,103.0,1.27,False)
D.text("U17, U18: 5.5 V for CC (VCONN), SBU and D+/D-.",93.98,106.0,1.27,False)
# --- connector-side AC caps
D.bank(["C401","C402","C403","C404"],101.6,r2(132.08),pitch=15.24)
D.box(91.44,113.03,185.42,161.29,"AC coupling, hub transmit to J1",SS)
D.text("RX lines have no caps here: the laptop's transmitter has them.",93.98,158.0,1.27,False)
# --- U13
UX,UY=238.76,68.58
D.place("U13",UX,UY,0,txt=(r2(UX-5.08),r2(UY+20.32),r2(UX-5.08),r2(UY+22.86)))
D.auto("U13",skip=("6","20","28","29","17"))
q_=D.pinpos("U13","17"); e=(r2(q_[0]-5.08),q_[1]); D.wire(q_,e,GND); D.power("power:GND","GND",e)
D.branch("U13","29",[(17.78,["R409"],["C419"])])
D.top_caps("U13",["6","20","28"],"3V3",["C415","C416"],side=-1,pitch=13.97)
q_=D.pinpos("U13","28"); yy=r2(q_[1]-10.16); xc=r2(q_[0]+5.08)
D.wire((q_[0],yy),(r2(xc+13.97),yy),"3V3"); D.junction((q_[0],yy)); D.junction((xc,yy))
for r_,x_ in (("C417",xc),("C418",r2(xc+13.97))): D.place(r_,x_,r2(yy+2.54),0)
q1,q2=D.pinpos("C417","2"),D.pinpos("C418","2"); D.wire(q1,q2,"GND"); D.power("power:GND","GND",q1)
D.box(190.5,12.7,289.56,113.03,"U13 TUSB1064, GPIO mode: I2C_EN tied low",CTL)
# --- straps, decoupling, EN
BY=132.08
D.bank(["R403","R404",None,"R405","R406","R407","R408"],200.66,BY,pitch=13.97)
D.box(190.5,115.57,408.94,161.29,"U13 SBU bias and EQ straps",CTL)
D.text("EQ1 = R, EQ0 = open: 6.6 dB. SSEQ1 = R, SSEQ0 = open: 5.1 dB. DPEQ1 = R, DPEQ0 = R: 6.5 dB. TI's example settings, tune on the bench.",193.04,158.0,1.27,False)
# --- hub and DP AC caps
HX=294.64
D.bank(["C405","C406","C407","C408",None,("R401","C413"),None,("C414","R402")],HX,43.18,pitch=13.97)
D.bank(["C409","C410","C411","C412"],HX,88.9,pitch=13.97)
D.box(292.1,12.7,408.94,113.03,"AC coupling: Sheet 7 hub, Sheet 5 bridge, AUX",(30,130,60))
D.text("Sheets 5 and 7 must not add their own caps on these lines.",292.1+2.54,110.0,1.27,False)
# --- control note
D.text("U13 starts in USB mode. MUX_CTL1 = H, MUX_CTL0 = H, MUX_FLIP = plug orientation gives USB 3.2 + 2 DP lanes. CTL1 = H, CTL0 = L is 4-lane DP, which drops USB: never advertise pin assignment C.",12.7,170.0,1.5,False)
D.text("No flip: USB on TX1/RX1, DP0 from TX2, DP1 from RX2. Flip: USB on TX2/RX2, DP0 from TX1, DP1 from RX1. DP2 and DP3 are unused and left open.",12.7,175.0,1.5,False)

# ================== Root ==================
R=Sheet("root","A3","USB-C hub: sheets 1-4 of 10 drawn")
nu=G["nu"]; ROOT_UUID=G["ROOT_UUID"]; SHEET_UUID=G["SHEET_UUID"]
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
HOSTS=["VBUS_HOST","HOST_CC1","HOST_CC2","DP_HPD","MUX_FLIP","MUX_CTL0","MUX_CTL1"]
PEND=["DP_LANE0_P","DP_LANE0_N","DP_LANE1_P","DP_LANE1_N","DP_AUX_P","DP_AUX_N","USB3_UP_TX_P","USB3_UP_TX_N","USB3_UP_RX_P","USB3_UP_RX_N","USB2_UP_P","USB2_UP_N"]
SX,SY=45.72,50.8; X4=281.94
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,55.88,3,SHARED,HOSTS+["PORT_CURRENT_SENSE"])
sheetblk(S3,45.72,127.0,63.5,20.32,4,[],["PORT_CURRENT_SENSE","PORT_RAIL_PG"])
sheetblk(S4,X4,SY,63.5,76.2,5,HOSTS,PEND)
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(HOSTS):
    y=r2(SY+5.08+i*5.08); R.wire((241.3,y),(X4,y),n)
y=r2(SY+5.08+7*5.08); p=(r2(241.3+7.62),y); R.wire((241.3,y),p,"PORT_CURRENT_SENSE"); R.label(p,"PORT_CURRENT_SENSE",(1,0))
for i,n in enumerate(["PORT_CURRENT_SENSE","PORT_RAIL_PG"]):
    y=r2(127.0+5.08+i*5.08); p=(r2(109.22+7.62),y); R.wire((109.22,y),p,n); R.label(p,n,(1,0))
for i,n in enumerate(PEND):
    y=r2(SY+5.08+i*5.08); p=(r2(X4+63.5+7.62),y); R.wire((r2(X4+63.5),y),p,n); R.label(p,n,(1,0))
R.text("Sheets 5-10 are not drawn yet. Unconnected labels go to sheets 5, 7, 8 and 9.",45.72,167.64,1.5,False)
GEN=lambda t:t.replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet4.py")
open(os.path.join(OUT,"upstream_port.kicad_sch"),"w").write(GEN(D.write(uuid_=str(uuid.uuid5(G["NS"],"file4")))))
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(GEN(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID)))
# ---------- expected nets ----------
e=json.load(open(os.path.join(OUT,"expected.json")))
for x in comps4:
    for p,(n,net) in x["pins"].items():
        if net==NC: e["nc"].append(f'{x["ref"]}.{p}'); continue
        name=net if net in GLOBALS else ("/"+net if net in HIER4 else f"/{S4}/{net}")
        e["nets"].setdefault(name,[]); e["nets"][name]=sorted(set(e["nets"][name])|{f'{x["ref"]}.{p}'})
e["refs"]=sorted(comps)
json.dump(e,open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheet 4 written;",len(comps4),"parts;",len(D.items),"items")
