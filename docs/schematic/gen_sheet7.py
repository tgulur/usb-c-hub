#!/usr/bin/env python3
"""Sheet 7 (usb_hub) and the new root. Runs gen_sheet6.py to the same folder, then adds Sheet 7.
Usage: gen_sheet7.py <output folder>"""
import os,sys,re,runpy,uuid,csv,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
sys.argv=["gen_sheet6.py",OUT]
T=runpy.run_path(os.path.join(HERE,"gen_sheet6.py"))
G=T["G"]; Sheet=T["Sheet"]; r2=G["r2"]
S1,S2,S3,S4,S5,S6=G["S1"],G["S2"],"power_rails","upstream_port","video_bridge","hdmi_out"; S7="usb_hub"
GND,NC,V33,VC="GND","NC","3V3","1V15_CORE"; LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
comps7=[]
def add(ref,value,mpn,fab,fp,sym,mfr,pins,**k): comps7.append(dict(sheet=S7,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins,**k))
UR,SA="Uni-Royal","Samsung Electro-Mechanics"
R02,C02="Resistor_SMD:R_0402_1005Metric","Capacitor_SMD:C_0402_1005Metric"
def res(ref,val,a,b):
    t={"100k":("100 kOhm 1% 0402","0402WGF1003TCE","C25741"),"10k":("10 kOhm 1% 0402","0402WGF1002TCE","C25744"),"200k":("200 kOhm 1% 0402","0402WGF2003TCE","C25764"),"12k":("12 kOhm 1% 0402","0402WGF1202TCE","C25752")}[val]
    add(ref,t[0],t[1],t[2],R02,"",UR,{"1":("1",a),"2":("2",b)})
def cap(ref,kind,a,b=GND):
    t={"100n":("100 nF 16V X7R 0402","CL05B104KO5NNNC","C1525",C02,SA),"10u":("10 uF 25V X5R 0603","CL10A106MA8NRNC","C96446","Capacitor_SMD:C_0603_1608Metric",SA),
       "1u":("1 uF 25V X5R 0402","CL05A105KA5NQNC","C52923",C02,SA),"33p":("33 pF 50V C0G 0402","0402CG330J500NT","C1562",C02,"FH")}[kind]
    add(ref,t[0],t[1],t[2],t[3],"",t[4],{"1":("1",a),"2":("2",b)})
# Port 1 is Ethernet: the non-removable strap can only name port 1 first (datasheet table 3-2)
PORTS={1:"ETH",2:"C1",3:"C2",4:"A1",5:"A2"}
PNUM={1:("5","6","7","8","10","11"),2:("14","15","16","17","19","20"),3:("27","28","29","30","32","33"),4:("34","35","36","37","39","40"),5:("81","82","83","84","86","87")}
CTL={1:"60",2:"59",3:"58",4:"57",5:"56"}
pins={"89":"USB2_UP_P","90":"USB2_UP_N","91":"USB3_UP_TX_P","92":"USB3_UP_TX_N","94":"USB3_UP_RX_P","95":"USB3_UP_RX_N","1":"U7_RESET","2":"U7_VBUS_MON",
 "21":"U7_STRAP1","22":"U7_STRAP2","23":"U7_STRAP3","69":"U7_NON_REM","70":"U7_BC_EN","24":GND,"63":"U7_TEST1","64":"U7_TEST2","65":"U7_TEST3","100":"U7_RBIAS","96":NC,"98":"U7_XTALI","97":"U7_XTALO",
 "42":V33,"41":V33,"77":NC,"49":NC,"50":NC,"51":NC,"52":NC,"54":NC,"74":NC,"4":NC,"12":NC,"13":NC,"80":NC,"101":GND}
for n in (9,18,25,31,38,55,78,85,93): pins[str(n)]=VC
for n in (26,43,53,62,67,79,88,99): pins[str(n)]=V33
PD=[("68","SPICLK"),("71","SPID1"),("72","SPID2"),("73","SPID3"),("44","PF3"),("45","PF4"),("46","PF5"),("47","PF6"),("48","PF7"),("61","PF18"),("3","PF31"),("66","PF19"),("75","PF26"),("76","PF27")]
for n,nm in PD: pins[n]=f"U7_{nm}"
for k,nm in PORTS.items():
    a=PNUM[k]
    pins[a[0]]=f"USB2_{nm}_P"; pins[a[1]]=f"USB2_{nm}_N"; pins[a[2]]=f"U7_TX{k}_P"; pins[a[3]]=f"U7_TX{k}_N"; pins[a[4]]=f"USB3_{nm}_RX_P"; pins[a[5]]=f"USB3_{nm}_RX_N"
    pins[CTL[k]]=f"PRT_CTL_{nm}"
add("U7","USB 3.2 Gen 2 hub","USB7206C-I/KDX","C3210686","Package_DFN_QFN:VQFN-100-1EP_12x12mm_P0.4mm_EP8x8mm","usb-c-hub-hub:USB7206C","Microchip",{k:(k,v) for k,v in pins.items()})
add("Y1","25 MHz crystal 20 pF, +/-20 ppm","X322525MSB4SI","C13740","Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm","usb-c-hub-video:Crystal_4P","YXC",{"1":("1","U7_XTALI"),"3":("3","U7_XTALO"),"2":("GND",GND),"4":("GND",GND)})
VCC=[f"C{i}" for i in range(701,710)]; VDC=[f"C{i}" for i in range(711,719)]
for c_ in VCC: cap(c_,"100n",VC)
cap("C710","10u",VC)
for c_ in VDC: cap(c_,"100n",V33)
cap("C719","10u",V33)
cap("C720","33p","U7_XTALI"); cap("C721","33p","U7_XTALO")
cap("C722","1u","U7_RESET"); cap("C723","100n","U7_VBUS_MON")
TXC=[]; i=724
for k,nm in PORTS.items():
    for s in "PN":
        cap(f"C{i}","100n",f"U7_TX{k}_{s}",f"USB3_{nm}_TX_{s}"); TXC.append(f"C{i}"); i+=1
res("R701","100k","VBUS_HOST","U7_VBUS_MON"); res("R702","100k","U7_VBUS_MON",GND)
add("D701","30V Schottky, VBUS_MON clamp to 3V3","BAT54WS","C7502694","Diode_SMD:D_SOD-323","Device:D_Schottky_Small","hongjiacheng",{"1":("K",V33),"2":("A","U7_VBUS_MON")})
res("R703","100k",V33,"U7_RESET")
res("R704","10k","U7_STRAP1",GND); res("R705","200k","U7_STRAP2",GND); res("R706","200k","U7_STRAP3",GND)
res("R707","200k",V33,"U7_NON_REM"); res("R708","200k","U7_BC_EN",GND)
res("R709","10k",V33,"U7_TEST1"); res("R710","10k",V33,"U7_TEST2"); res("R711","10k",V33,"U7_TEST3")
res("R712","12k","U7_RBIAS",GND)
PDR=[]
for j,(n,nm) in enumerate(PD):
    r_=f"R{713+j}"; res(r_,"100k",f"U7_{nm}",GND); PDR.append(r_)
# Approved option: not fitted. Fitting them makes the hub wait in its SMBus stage for the MCU
LNK=("0 Ohm 0402","0402WGF0000TCE","C17168")
add("R727",LNK[0],LNK[1],LNK[2],R02,"",UR,{"1":("1","U7_PF26"),"2":("2","I2C_SYS_SCL")},dnp=True)
add("R728",LNK[0],LNK[1],LNK[2],R02,"",UR,{"1":("1","U7_PF27"),"2":("2","I2C_SYS_SDA")},dnp=True)
# ---------- checks ----------
err=[]
HIER7={"I2C_SYS_SCL":"sheet 2","I2C_SYS_SDA":"sheet 2","VBUS_HOST":"sheet 4","USB2_UP_P":"sheet 4","USB2_UP_N":"sheet 4","USB3_UP_TX_P":"sheet 4","USB3_UP_TX_N":"sheet 4","USB3_UP_RX_P":"sheet 4","USB3_UP_RX_N":"sheet 4"}
PORTNETS=[]
for nm,sh in (("ETH","sheet 10"),("C1","sheet 8"),("C2","sheet 8"),("A1","sheet 9"),("A2","sheet 9")):
    for n in (f"USB2_{nm}_P",f"USB2_{nm}_N",f"USB3_{nm}_TX_P",f"USB3_{nm}_TX_N",f"USB3_{nm}_RX_P",f"USB3_{nm}_RX_N",f"PRT_CTL_{nm}"):
        HIER7[n]=sh; PORTNETS.append(n)
GLOBALS={GND,V33,"5V_PORT","V_HV",VC,"1V2_VIDEO"}
comps=G["comps"]
for k,n in collections.Counter(x["ref"] for x in comps7).items():
    if n>1 or k in comps: err.append("duplicate ref "+k)
nets=collections.defaultdict(list)
for x in comps7:
    for p,(n,net) in x["pins"].items():
        if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
for net,nd in nets.items():
    if len(nd)<2 and net not in HIER7 and net not in GLOBALS: err.append(f"{net} one node {nd}")
for x in comps7:
    lib,name=x["fp"].split(":"); path=f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
    if not os.path.exists(path): err.append("no footprint "+x["fp"]); continue
    have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
    if set(x["pins"])!=have: err.append(f'{x["ref"]} {x["fp"]}: pins {sorted(set(x["pins"])^have)}')
# Polarity and port wiring against the symbol's own pin names
SYMTXT=open(os.path.join(ROOT,"lib","usb-c-hub-hub.kicad_sym")).read(); PN={}
for nm,num in re.findall(r'\(name "([^"]*)".*?\(number "([^"]*)"',SYMTXT):
    for n in num.strip("[]").split(","): PN[n]=nm
if set(PN)!=set(pins): err.append(f"U7 pins differ {sorted(set(PN)^set(pins))}")
for num,net in pins.items():
    nm=PN[num]
    m=re.match(r'USB([23])(UP|DN)_(TX|RX)?D([PM])(\d?)',nm)
    if m and net!=V33:
        sp=net.endswith("_P")==(m.group(4)=="P")
        if not sp: err.append(f"polarity pin {num} {nm} on {net}")
        if m.group(3)=="RX" and "RX" not in net: err.append(f"direction pin {num} {nm} on {net}")
        if m.group(3)=="TX" and "TX" not in net: err.append(f"direction pin {num} {nm} on {net}")
if err: sys.exit("\n".join(err))
# ---------- tables ----------
NLDIR=os.path.join(HERE,"..","netlists")
with open(os.path.join(NLDIR,"sheet7_usb_hub.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
    for x in comps7:
        for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,PN.get(p,n) if x["ref"]=="U7" else n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
o=["# Sheet 7: usb_hub connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint |\n|---|---|---|---|---|")
for x in comps7: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} |')
open(os.path.join(NLDIR,"tables_sheet7.md"),"w").write("\n".join(o)+"\n")
# ---------- connect to the drawing engine ----------
for x in comps7: comps[x["ref"]]=x
G["SHEET_UUID"][S7]=str(uuid.uuid5(G["NS"],S7)); G["HIER"][S7]=HIER7
G["LIBTXT"]["usb-c-hub-hub"]=SYMTXT
G["COL"][:0]=[(r'^USB3_(ETH|C|A)|^U7_TX',(150,70,20)),(r'^USB2_(ETH|C|A)',(20,90,190)),(r'^PRT_CTL',(30,130,60)),(r'^U7_',(90,90,90))]
for x in comps7:
    for p,(n,net) in x["pins"].items(): G["NODECOUNT"][(S7,net)]=G["NODECOUNT"].get((S7,net),0)+1
_short=G["short"]; SH={"U7":"USB7206C","Y1":"25MHz 20pF","D701":"BAT54WS"}
G["short"]=lambda c:SH.get(c["ref"]) or _short(c)
_mfr=G["NL"]["mfr"]; MF={x["mpn"]:x["mfr"] for x in comps7}
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
G["SEQ"][0]=max(G["SEQ"][0],700)
# ---------- drawing ----------
H=Sheet(S7,"A2","Sheet 7: usb_hub")
UX,UY=241.3,200.66
H.place("U7",UX,UY,0,txt=(r2(UX-7.62),r2(UY-2.54),r2(UX-7.62),UY))
caps_pins=("9","18","25","31","38","55","78","85","93","26","43","53","62","67","79","88","99")
H.auto("U7",skip=caps_pins+("98","97"))
H.top_caps("U7",["9","18","25","31","38","55","78","85","93"],VC,VCC+["C710"],side=-1,pitch=16.51)
H.top_caps("U7",["26","43","53","62","67","79","88","99"],V33,VDC+["C719"],pitch=16.51)
# Crystal under the left pins
pi,po=H.pinpos("U7","98"),H.pinpos("U7","97")
xb=r2(pi[0]-7.62); cx=r2(xb-7.62); xa=r2(xb-15.24); yc=r2(po[1]+7.62)
H.place("Y1",cx,yc,0,txt=(r2(xa+1.27),r2(yc-5.08),r2(xa+1.27),r2(yc-2.54)))
H.wire((xa,yc),H.pinpos("Y1","1"),"U7_XTALI"); H.wire(H.pinpos("Y1","3"),(xb,yc),"U7_XTALO")
H.path_([pi,(xa,pi[1]),(xa,yc)],"U7_XTALI"); H.path_([po,(xb,po[1]),(xb,yc)],"U7_XTALO")
H.place("C720",xa,r2(yc+2.54),0,txt=(r2(xa-9.53),r2(yc+1.27),r2(xa-9.53),r2(yc+3.81))); H.place("C721",xb,r2(yc+2.54),0)
H.junction((xa,yc)); H.junction((xb,yc))
e=(r2(xa-2.54),pi[1]); H.wire((xa,pi[1]),e,"U7_XTALI"); H.junction((xa,pi[1])); H.label(e,"U7_XTALI",(-1,0))
e=(r2(xb+2.54),yc); H.wire((xb,yc),e,"U7_XTALO"); H.label(e,"U7_XTALO",(1,0))
for q in (H.pinpos("C720","2"),H.pinpos("C721","2"),H.pinpos("Y1","2")): H.power("power:GND","GND",q)
# Left: VBUS monitor, reset, straps
BX=38.1; Y1_=142.24
H.bank([("R701","R702"),"C723",None,None,("R703","C722"),None,"R712"],BX,Y1_,pitch=16.51)
DX=r2(BX+33.02)
H.place("D701",DX,r2(Y1_+2.54),270)
k_,a_=H.pinpos("D701","1"),H.pinpos("D701","2")
e=(k_[0],r2(k_[1]-2.54)); H.wire(k_,e,V33); H.power(G["RAILS"][V33],V33,e)
e=(a_[0],r2(a_[1]+2.54)); H.wire(a_,e,"U7_VBUS_MON"); H.label(e,"U7_VBUS_MON",(0,1))
H.bank(["R704","R705","R706","R707","R708",None,"R709","R710","R711"],BX,r2(Y1_+55.88),pitch=16.51)
H.text("VBUS_HOST reaches 20 V. Divider gives 2.5 V at 5 V; D701 clamps at 20 V; C723 rides through a Fast Role Swap gap.",BX,r2(Y1_+33.02),1.27,False)
H.text("Port 1 non-removable (R707 up). Battery charging off (R708 down). Strap Configuration 3 (R704, R705, R706).",BX,r2(Y1_+88.9),1.27,False)
H.text("SLV_I2C stays pulled low: pull-ups there stop the hub in its SMBus stage. R727, R728 not fitted; fit only to test MCU control.",BX,r2(Y1_+91.44),1.27,False)
# Below: unused PF and SPI pins, each with its own weak pull-down
BY=r2(UY+96.52)
H.bank(PDR+[None,"R727","R728"],r2(UX-127.0),BY,pitch=16.51)
H.text("Unused I2S, I2C, MIC_DET and SPI pins: weak pull-down each, per datasheet tables 3-1 and 3-6.",r2(UX-127.0),r2(BY+15.24),1.27,False)
# Right: downstream TX coupling
CX_=r2(UX+73.66)
H.bank(TXC[:6],CX_,r2(UY-58.42),pitch=16.51); H.bank(TXC[6:],CX_,r2(UY-22.86),pitch=16.51)
H.text("Hub TX AC coupling, 100 nF. Sheets 8, 9 and 10 must not add caps on USB3_*_TX. Upstream caps are on sheet 4.",CX_,r2(UY+12.7),1.27,False)
H.text("Ports: 1 Ethernet (sheet 10), 2 and 3 USB-C (sheet 8), 4 and 5 USB-A (sheet 9). Port 6 disabled: DP6, DM6 at 3.3 V.",CX_,r2(UY+15.24),1.27,False)
H.text("PRT_CTL: open drain with internal 50k pull-up. Enables the port switch and senses its active-low fault.",CX_,r2(UY+17.78),1.27,False)
H.text("RESET_N: 100k, 1 uF, up after both rails. RBIAS R712 at the pin, with a low impedance return.",CX_,r2(UY+20.32),1.27,False)
H.box(20.32,60.96,r2(CX_+127.0),r2(BY+22.86),"U7 USB7206C: USB 3.2 Gen 2 hub, VDD33 3.3 V, VCORE 1.15 V, 25 MHz",(150,70,20))
open(os.path.join(OUT,"usb_hub.kicad_sch"),"w").write(H.write(uuid_=str(uuid.uuid5(G["NS"],"file7"))).replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet7.py"))
# ================== Root ==================
R=Sheet("root","A2","USB-C hub: sheets 1-7 of 10 drawn")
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
def stubs(x,y,names,d,skip=()):
    for i,n in enumerate(names):
        if n in skip: continue
        yy=r2(y+5.08+i*5.08); p=(r2(x+d*7.62),yy); R.wire((x,yy),p,n); R.label(p,n,(d,0))
SHARED=["VBUS_CHG","CHG_CC1","CHG_CC2","SINK_EN","CHG_MON"]
HOSTS=["VBUS_HOST","HOST_CC1","HOST_CC2","DP_HPD","MUX_FLIP","MUX_CTL0","MUX_CTL1"]
S2R=HOSTS+["PORT_CURRENT_SENSE","PORT_RAIL_PG","I2C_SYS_SCL","I2C_SYS_SDA"]
S4R=["DP_LANE0_P","DP_LANE0_N","DP_LANE1_P","DP_LANE1_N","DP_AUX_P","DP_AUX_N","U13_AUX_P","U13_AUX_N","USB3_UP_TX_P","USB3_UP_TX_N","USB3_UP_RX_P","USB3_UP_RX_N","USB2_UP_P","USB2_UP_N"]
S5L=["DP_LANE0_P","DP_LANE0_N","DP_LANE1_P","DP_LANE1_N","DP_AUX_P","DP_AUX_N","U13_AUX_P","U13_AUX_N","DP_HPD","I2C_SYS_SCL","I2C_SYS_SDA"]
TMDS=["TMDS_CLK_P","TMDS_CLK_N","TMDS_D0_P","TMDS_D0_N","TMDS_D1_P","TMDS_D1_N","TMDS_D2_P","TMDS_D2_N","HDMI_HPD","HDMI_DDC_SDA","HDMI_DDC_SCL","HDMI_CEC"]
S7L=["VBUS_HOST","USB2_UP_P","USB2_UP_N","USB3_UP_TX_P","USB3_UP_TX_N","USB3_UP_RX_P","USB3_UP_RX_N"]
SX,SY=45.72,50.8; X4=281.94; XR=431.8
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,66.04,3,SHARED,S2R)
sheetblk(S3,45.72,142.24,63.5,20.32,4,[],["PORT_CURRENT_SENSE","PORT_RAIL_PG"])
sheetblk(S4,X4,SY,63.5,81.28,5,HOSTS,S4R)
sheetblk(S5,X4,157.48,63.5,71.12,6,S5L,TMDS)
sheetblk(S6,XR,SY,63.5,66.04,7,TMDS,[])
sheetblk(S7,XR,139.7,63.5,190.5,8,S7L,PORTNETS)
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(HOSTS):
    y=r2(SY+5.08+i*5.08); R.wire((241.3,y),(X4,y),n)
    if n in ("DP_HPD","VBUS_HOST"): R.label((251.46,y),n,(1,0))
stubs(241.3,SY,S2R,1,skip=HOSTS)
stubs(109.22,142.24,["PORT_CURRENT_SENSE","PORT_RAIL_PG"],1)
stubs(r2(X4+63.5),SY,S4R,1)
stubs(X4,157.48,S5L,-1)
stubs(r2(X4+63.5),157.48,TMDS,1)
stubs(XR,SY,TMDS,-1)
stubs(XR,139.7,S7L,-1)
stubs(r2(XR+63.5),139.7,PORTNETS,1)
R.text("Sheets 8-10 are not drawn yet. Labels on the right of usb_hub go to them.",45.72,190.5,1.5,False)
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID).replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet7.py"))
e=json.load(open(os.path.join(OUT,"expected.json")))
for x in comps7:
    for p,(n,net) in x["pins"].items():
        if net==NC: e["nc"].append(f'{x["ref"]}.{p}'); continue
        name=net if net in GLOBALS else ("/"+net if net in HIER7 else f"/{S7}/{net}")
        e["nets"][name]=sorted(set(e["nets"].get(name,[]))|{f'{x["ref"]}.{p}'})
e["refs"]=sorted(comps)
json.dump(e,open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheet 7 written;",len(comps7),"parts;",len(H.items),"items")
