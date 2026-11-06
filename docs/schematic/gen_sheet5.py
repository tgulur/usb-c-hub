#!/usr/bin/env python3
"""Sheet 5 (video_bridge) and the new root. Runs gen_sheet4.py to the same folder, then adds Sheet 5.
Usage: gen_sheet5.py <output folder>"""
import os,sys,re,runpy,uuid,csv,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
sys.argv=["gen_sheet4.py",OUT]
T=runpy.run_path(os.path.join(HERE,"gen_sheet4.py"))
G=T["G"]; Sheet=T["Sheet"]; S1,S2,S3,S4=T["S1"],T["S2"],T["S3"],T["S4"]; S5="video_bridge"; r2=G["r2"]
GND,NC="GND","NC"; V33,V12="3V3","1V2_VIDEO"
comps5=[]
def add(ref,value,mpn,fab,fp,sym,mfr,pins,**k): comps5.append(dict(sheet=S5,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins,**k))
UR,SA,FH="Uni-Royal","Samsung Electro-Mechanics","FH"
R02,C02="Resistor_SMD:R_0402_1005Metric","Capacitor_SMD:C_0402_1005Metric"
def res(ref,val,a,b,**k):
    t={"100k":("100 kOhm 1% 0402","0402WGF1003TCE","C25741"),"10k":("10 kOhm 1% 0402","0402WGF1002TCE","C25744"),"4k7":("4.7 kOhm 1% 0402","0402WGF4701TCE","C25900"),"12k":("12 kOhm 1% 0402","0402WGF1202TCE","C25752"),"0R":("0 Ohm 0402","0402WGF0000TCE","C17168")}[val]
    add(ref,t[0],t[1],t[2],R02,"",UR,{"1":("1",a),"2":("2",b)},**k)
def cap(ref,kind,a):
    t={"100n":("100 nF 16V X7R 0402","CL05B104KO5NNNC","C1525",C02,SA),"10u":("10 uF 25V X5R 0603","CL10A106MA8NRNC","C96446","Capacitor_SMD:C_0603_1608Metric",SA),
       "1u":("1 uF 25V X5R 0402","CL05A105KA5NQNC","C52923",C02,SA),"33p":("33 pF 50V C0G 0402","0402CG330J500NT","C1562",C02,FH)}[kind]
    add(ref,t[0],t[1],t[2],t[3],"",t[4],{"1":("1",a),"2":("2",GND)})
VID="usb-c-hub-video:"
pins={"13":"DP_LANE0_P","14":"DP_LANE0_N","16":"DP_LANE1_P","17":"DP_LANE1_N","19":NC,"20":NC,"22":NC,"23":NC,"29":"DP_AUX_P","28":"DP_AUX_N","30":"U9_DCAUXP","27":"U9_DCAUXN","36":"DP_HPD","35":NC,"37":"U9_RST","25":NC,"31":"U9_XTALI","32":"U9_XTALO",
 "2":"TMDS_CLK_P","1":"TMDS_CLK_N","5":"TMDS_D0_P","4":"TMDS_D0_N","8":"TMDS_D1_P","7":"TMDS_D1_N","11":"TMDS_D2_P","10":"TMDS_D2_N","44":"HDMI_HPD","45":"HDMI_DDC_SDA","46":"HDMI_DDC_SCL","24":"HDMI_CEC",
 "39":"I2C_SYS_SDA","40":"I2C_SYS_SCL","38":"U9_INT","42":"U9_ADDR","43":"U9_MODE","47":"U9_BB_DP","48":"U9_BB_DM","26":"U9_REXT",
 "3":V12,"9":V12,"15":V12,"21":V12,"12":V12,"34":V12,"6":V33,"18":V33,"33":V33,"41":V33,"49":GND}
add("U9","DP 1.4 to HDMI 2.0 bridge, owner supplied","LT8711UXC_U3Q10CEM","Owner-supplied","Package_DFN_QFN:QFN-48-1EP_6x6mm_P0.4mm_EP4.6x4.6mm",VID+"LT8711UXC","Lontium",{k:(k,v) for k,v in pins.items()})
add("Y3","27 MHz crystal 20 pF, +/-20 ppm","X322527MSB4SI","C9008","Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",VID+"Crystal_4P","YXC",{"1":("1","U9_XTALI"),"3":("3","U9_XTALO"),"2":("GND",GND),"4":("GND",GND)})
for i,x in enumerate(("C501","C502","C503","C504","C505","C506")): cap(x,"100n",V12)
cap("C507","10u",V12)
for x in ("C508","C509","C510","C511"): cap(x,"100n",V33)
cap("C512","10u",V33)
cap("C513","33p","U9_XTALI"); cap("C514","33p","U9_XTALO")
res("R501","100k",V33,"U9_RST"); cap("C515","1u","U9_RST")
res("R502","4k7",V33,"I2C_SYS_SCL",dnp=True); res("R503","4k7",V33,"I2C_SYS_SDA",dnp=True)
res("R504","10k","U9_ADDR",GND)
res("R505","12k","U9_REXT",GND)
res("R506","100k","DP_HPD",GND)
res("R507","10k",V33,"U9_MODE",dnp=True); res("R508","10k","U9_MODE",GND,dnp=True)
res("R509","0R","U9_DCAUXP","U13_AUX_P",dnp=True); res("R510","0R","U9_DCAUXN","U13_AUX_N",dnp=True)
add("J10","Bridge firmware and debug pads","pads","none","Connector_PinHeader_1.27mm:PinHeader_1x07_P1.27mm_Vertical","Connector:Conn_01x07_Pin","same",
    {"1":("3V3",V33),"2":("GND",GND),"3":("SCL","I2C_SYS_SCL"),"4":("SDA","I2C_SYS_SDA"),"5":("DP","U9_BB_DP"),"6":("DM","U9_BB_DM"),"7":("INT","U9_INT")})
# ---------- checks ----------
err=[]; LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
HIER5={"DP_HPD":"sheets 2, 4","DP_LANE0_P":"sheet 4","DP_LANE0_N":"sheet 4","DP_LANE1_P":"sheet 4","DP_LANE1_N":"sheet 4","DP_AUX_P":"sheet 4","DP_AUX_N":"sheet 4",
 "TMDS_CLK_P":"sheet 6","TMDS_CLK_N":"sheet 6","TMDS_D0_P":"sheet 6","TMDS_D0_N":"sheet 6","TMDS_D1_P":"sheet 6","TMDS_D1_N":"sheet 6","TMDS_D2_P":"sheet 6","TMDS_D2_N":"sheet 6",
 "HDMI_HPD":"sheet 6","I2C_SYS_SCL":"sheet 2","I2C_SYS_SDA":"sheet 2","U13_AUX_P":"sheet 4","U13_AUX_N":"sheet 4","HDMI_DDC_SDA":"sheet 6","HDMI_DDC_SCL":"sheet 6","HDMI_CEC":"sheet 6"}
GLOBALS={GND,V33,"5V_PORT","V_HV","1V15_CORE",V12}
comps=G["comps"]
for k,n in collections.Counter(x["ref"] for x in comps5).items():
    if n>1 or k in comps: err.append("duplicate ref "+k)
nets=collections.defaultdict(list)
for x in comps5:
    for p,(n,net) in x["pins"].items():
        if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
for net,nd in nets.items():
    if len(nd)<2 and net not in HIER5 and net not in GLOBALS: err.append(f"{net} one node {nd}")
for x in comps5:
    lib,name=x["fp"].split(":"); path=f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
    if not os.path.exists(path): err.append("no footprint "+x["fp"]); continue
    have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
    if set(x["pins"])!=have: err.append(f'{x["ref"]} {x["fp"]}: pins {sorted(set(x["pins"])^have)}')
# Polarity against the datasheet's own pin names: DP lanes and TMDS
SYMTXT=open(os.path.join(ROOT,"lib","usb-c-hub-video.kicad_sym")).read()
PN=dict((num,nm) for nm,num in re.findall(r'\(name "([^"]+)".*?\(number "(\d+)"',SYMTXT[:SYMTXT.index('(symbol "Crystal_4P"')]))
# Stacked symbol pins carry the name for every pad in the bracket
for nm,nums in re.findall(r'\(name "([^"]+)".*?\(number "\[([\d,]+)\]"',SYMTXT[:SYMTXT.index('(symbol "Crystal_4P"')]):
    for k in nums.split(","): PN[k]=nm
for num,net in pins.items():
    nm=PN.get(num,"")
    if net.startswith("DP_LANE"):
        if not nm.endswith(f"_D{net[7]}{net[-1]}"): err.append(f"pin {num} {nm} on {net}")
    if net.startswith("TMDS_"):
        want="HTX_"+("C" if "CLK" in net else net[5:7])+net[-1]
        if nm!=want: err.append(f"pin {num} {nm} on {net}")
if err: sys.exit("\n".join(err))
# ---------- tables ----------
NLDIR=os.path.join(HERE,"..","netlists")
with open(os.path.join(NLDIR,"sheet5_video_bridge.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
    for x in comps5:
        for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,PN.get(p,n) if x["ref"]=="U9" else n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
o=["# Sheet 5: video_bridge connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint | Fit |\n|---|---|---|---|---|---|")
for x in comps5: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} | {"DNP" if x.get("dnp") else "Yes"} |')
open(os.path.join(NLDIR,"tables_sheet5.md"),"w").write("\n".join(o)+"\n")
# ---------- connect to the drawing engine ----------
for x in comps5: comps[x["ref"]]=x
G["SHEET_UUID"][S5]=str(uuid.uuid5(G["NS"],S5)); G["HIER"][S5]=HIER5
G["LIBTXT"]["usb-c-hub-video"]=SYMTXT
G["COL"][:0]=[(r'^TMDS',(170,40,120)),(r'^HDMI_',(0,120,120)),(r'^U9_(XTAL)',(120,90,30)),(r'^U9_(CS|INT|BB)',(20,90,190)),(r'^U9_',(90,90,90))]
for x in comps5:
    for p,(n,net) in x["pins"].items(): G["NODECOUNT"][(S5,net)]=G["NODECOUNT"].get((S5,net),0)+1
_short=G["short"]; SH={"U9":"LT8711UXC","Y3":"27MHz 20pF","J10":"Bridge debug pads"}
G["short"]=lambda c:SH.get(c["ref"]) or _short(c)
_mfr=G["NL"]["mfr"]; MF={x["mpn"]:x["mfr"] for x in comps5}
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
G["SEQ"][0]=max(G["SEQ"][0],500)
# ---------- drawing ----------
E=Sheet(S5,"A2","Sheet 5: video_bridge")
UX,UY=165.1,121.92
E.place("U9",UX,UY,0,txt=(r2(UX-7.62),r2(UY-2.54),r2(UX-7.62),UY))
E.auto("U9",skip=("3","9","15","21","12","34","6","18","33","41","31","32","26","37"))
E.branch("U9","37",[(43.18,["R501"],["C515"])])
E.top_caps("U9",["3","9","15","21","12","34"],V12,["C501","C502","C503","C504","C505","C506","C507"],side=-1)
E.top_caps("U9",["6","18","33","41"],V33,["C508","C509","C510","C511","C512"])
E.hang("U9","26","U9_REXT","R505")
# Crystal under the left pins
pi,po=E.pinpos("U9","31"),E.pinpos("U9","32")
xb=r2(pi[0]-7.62); cx=r2(xb-7.62); xa=r2(xb-15.24); yc=r2(UY+35.56)
E.place("Y3",cx,yc,0,txt=(r2(xa+1.27),r2(yc-5.08),r2(xa+1.27),r2(yc-2.54)))
E.wire((xa,yc),E.pinpos("Y3","1"),"U9_XTALI"); E.wire(E.pinpos("Y3","3"),(xb,yc),"U9_XTALO")
E.path_([pi,(xa,pi[1]),(xa,yc)],"U9_XTALI"); E.path_([po,(xb,po[1]),(xb,yc)],"U9_XTALO")
E.place("C513",xa,r2(yc+2.54),0,txt=(r2(xa-9.53),r2(yc+1.27),r2(xa-9.53),r2(yc+3.81))); E.place("C514",xb,r2(yc+2.54),0)
E.junction((xa,yc)); E.junction((xb,yc))
e=(r2(xa-2.54),pi[1]); E.wire((xa,pi[1]),e,"U9_XTALI"); E.junction((xa,pi[1])); E.label(e,"U9_XTALI",(-1,0))
e=(r2(xb+2.54),yc); E.wire((xb,yc),e,"U9_XTALO"); E.label(e,"U9_XTALO",(1,0))
for q in (E.pinpos("C513","2"),E.pinpos("C514","2"),E.pinpos("Y3","2")): E.power("power:GND","GND",q)
E.box(38.1,50.8,262.89,r2(yc+19.05),"U9 LT8711UXC: 2-lane DP from U13 to HDMI TMDS",(170,40,120))
TX=40.64; TY=r2(yc+11.43)
E.text("DP_LANE0/1 and DP_AUX are AC coupled on sheet 4 (C409-C414): no caps here. D2 and D3 stay open.",TX,TY,1.27,False)
E.text("Pin 36 drives DP_HPD; it is shared with CC1 and must be set to HPD in firmware. Place one 100 nF at each VCC pin, 10 uF per rail.",TX,r2(TY+2.54),1.27,False)
E.text("Power-up: VDD12 at least 1 ms after VCC33_IO (U38 delay, sheet 3); RST_N at least 12 ms after VDD12 (100k, 1 uF: about 66 ms).",TX,r2(TY+5.08),1.27,False)
# Straps, reset, debug
BX=274.32
E.bank(["R502","R503","R504","R506",None,("R507","R508"),None,"R509","R510"],BX,88.9,pitch=16.51)
E.place("J10",r2(BX+5.08),127.0,0,txt=(r2(BX),r2(127.0-10.16),r2(BX),r2(127.0+11.43)))
E.auto("J10")
E.box(265.43,63.5,420.37,r2(yc+19.05),"Straps, reset, firmware pads",(90,90,90))
E.text("I2C_ADDR low: address 0x52 (8-bit).",268.0,r2(yc+1.27),1.27,False)
E.text("MODE_SEL levels are not in datasheet R0.1.",268.0,r2(yc+3.81),1.27,False)
E.text("R507, R508 not fitted until Lontium confirms.",268.0,r2(yc+6.35),1.27,False)
E.text("R509, R510: fit to give pins 30, 27 DC AUX from U13's side of C413, C414.",268.0,r2(yc+8.89),1.27,False)
E.text("R502, R503 not fitted: sheet 2's R296, R297 pull up I2C_SYS.",268.0,r2(yc+11.43),1.27,False)
# ================== Root ==================
R=Sheet("root","A3","USB-C hub: sheets 1-5 of 10 drawn")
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
VIDIN=["DP_LANE0_P","DP_LANE0_N","DP_LANE1_P","DP_LANE1_N","DP_AUX_P","DP_AUX_N","DP_HPD"]
TMDS=["TMDS_CLK_P","TMDS_CLK_N","TMDS_D0_P","TMDS_D0_N","TMDS_D1_P","TMDS_D1_N","TMDS_D2_P","TMDS_D2_N","HDMI_HPD","HDMI_DDC_SDA","HDMI_DDC_SCL","HDMI_CEC"]
SX,SY=45.72,50.8; X4=281.94; Y5=147.32
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,55.88,3,SHARED,HOSTS+["PORT_CURRENT_SENSE"])
sheetblk(S3,45.72,127.0,63.5,20.32,4,[],["PORT_CURRENT_SENSE","PORT_RAIL_PG"])
sheetblk(S4,X4,SY,63.5,76.2,5,HOSTS,PEND)
sheetblk(S5,X4,Y5,63.5,66.04,6,VIDIN,TMDS)
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(HOSTS):
    y=r2(SY+5.08+i*5.08); R.wire((241.3,y),(X4,y),n)
    if n=="DP_HPD": R.label((251.46,y),n,(1,0))
y=r2(SY+5.08+7*5.08); p=(r2(241.3+7.62),y); R.wire((241.3,y),p,"PORT_CURRENT_SENSE"); R.label(p,"PORT_CURRENT_SENSE",(1,0))
for i,n in enumerate(["PORT_CURRENT_SENSE","PORT_RAIL_PG"]):
    y=r2(127.0+5.08+i*5.08); p=(r2(109.22+7.62),y); R.wire((109.22,y),p,n); R.label(p,n,(1,0))
for i,n in enumerate(PEND):
    y=r2(SY+5.08+i*5.08); p=(r2(X4+63.5+7.62),y); R.wire((r2(X4+63.5),y),p,n); R.label(p,n,(1,0))
for i,n in enumerate(VIDIN):
    y=r2(Y5+5.08+i*5.08); p=(r2(X4-7.62),y); R.wire((X4,y),p,n); R.label(p,n,(-1,0))
for i,n in enumerate(TMDS):
    y=r2(Y5+5.08+i*5.08); p=(r2(X4+63.5+7.62),y); R.wire((r2(X4+63.5),y),p,n); R.label(p,n,(1,0))
R.text("Sheets 6-10 are not drawn yet. Unconnected labels go to sheets 6, 7, 8 and 9.",45.72,167.64,1.5,False)
GEN=lambda t:t.replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet5.py")
open(os.path.join(OUT,"video_bridge.kicad_sch"),"w").write(GEN(E.write(uuid_=str(uuid.uuid5(G["NS"],"file5")))))
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(GEN(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID)))
# ---------- expected nets ----------
e=json.load(open(os.path.join(OUT,"expected.json")))
for x in comps5:
    for p,(n,net) in x["pins"].items():
        if net==NC: e["nc"].append(f'{x["ref"]}.{p}'); continue
        name=net if net in GLOBALS else ("/"+net if net in HIER5 else f"/{S5}/{net}")
        e["nets"][name]=sorted(set(e["nets"].get(name,[]))|{f'{x["ref"]}.{p}'})
e["refs"]=sorted(comps)
json.dump(e,open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheet 5 written;",len(comps5),"parts;",len(E.items),"items")
