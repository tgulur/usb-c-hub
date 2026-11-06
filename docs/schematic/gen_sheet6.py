#!/usr/bin/env python3
"""Sheet 6 (hdmi_out). Runs gen_sheet5.py to the same folder, then adds Sheet 6. The root is written by gen_sheet7.py.
Usage: gen_sheet6.py <output folder>"""
import os,sys,re,runpy,uuid,csv,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
sys.argv=["gen_sheet5.py",OUT]
T=runpy.run_path(os.path.join(HERE,"gen_sheet5.py"))
G=T["G"]; Sheet=T["Sheet"]; S6="hdmi_out"; r2=G["r2"]
GND,NC="GND","NC"; PT="usb-c-hub-ports:"; LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
comps6=[]
def add(ref,value,mpn,fab,fp,sym,mfr,pins,**k): comps6.append(dict(sheet=S6,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins,**k))
R02="Resistor_SMD:R_0402_1005Metric"
def res(ref,val,mpn,fab,a,b): add(ref,val,mpn,fab,R02,"","Uni-Royal",{"1":("1",a),"2":("2",b)})
# ---- J6: TMDS shields and DDC/CEC ground to GND, utility pin open
add("J6","HDMI type A receptacle","10029449-111RLF","C427307","Connector_Video:HDMI_A_Amphenol_10029449-x01xLF_Horizontal","Connector:HDMI_A","Amphenol ICC",{
 "1":("D2+","TMDS_D2_P"),"2":("D2S",GND),"3":("D2-","TMDS_D2_N"),"4":("D1+","TMDS_D1_P"),"5":("D1S",GND),"6":("D1-","TMDS_D1_N"),"7":("D0+","TMDS_D0_P"),"8":("D0S",GND),"9":("D0-","TMDS_D0_N"),
 "10":("CK+","TMDS_CLK_P"),"11":("CKS",GND),"12":("CK-","TMDS_CLK_N"),"13":("CEC","HDMI_CEC"),"14":("UTILITY",NC),"15":("SCL","HDMI_DDC_SCL"),"16":("SDA","HDMI_DDC_SDA"),"17":("GND",GND),"18":("+5V","HDMI_5V"),"19":("HPD","HDMI_HPD"),"SH":("SH",GND)})
def esd(ref,kind,nets):
    mpn,fab,val,nm={"02":("TPD4E02B04DQAR","C106794","10 Gbps ESD array",("IO1","IO2","IO3","IO4")),"05":("TPD4E05U06DQAR","C138714","5.5V ESD array",("D1+","D1-","D2+","D2-"))}[kind]
    p={"3":("GND",GND),"8":("GND",GND),"6":("NC",NC),"7":("NC",NC),"9":("NC",NC),"10":("NC",NC)}
    for num,n,net in zip(("1","2","4","5"),nm,nets): p[num]=(n,net)
    add(ref,val,mpn,fab,"Package_SON:USON-10_2.5x1.0mm_P0.5mm",PT+("TPD4E02B04" if kind=="02" else "TPD4E05U06"),"Texas Instruments",p)
esd("U33","02",("TMDS_CLK_P","TMDS_CLK_N","TMDS_D0_P","TMDS_D0_N"))
esd("U40","02",("TMDS_D1_P","TMDS_D1_N","TMDS_D2_P","TMDS_D2_N"))
esd("U41","05",("HDMI_DDC_SDA","HDMI_DDC_SCL","HDMI_CEC","HDMI_HPD"))
add("F601","PTC fuse, hold 200 mA, 30V, 4.5 Ohm max","JK-SMD0805-020-30V","C516070","Fuse:Fuse_0805_2012Metric","Device:Polyfuse_Small","Jinrui",{"1":("1","5V_PORT"),"2":("2","HDMI_5V")})
add("C601","100 nF 16V X7R 0402","CL05B104KO5NNNC","C1525","Capacitor_SMD:C_0402_1005Metric","","Samsung Electro-Mechanics",{"1":("1","HDMI_5V"),"2":("2",GND)})
res("R601","2 kOhm 1% 0402","0402WGF2001TCE","C4109","HDMI_5V","HDMI_DDC_SDA"); res("R602","2 kOhm 1% 0402","0402WGF2001TCE","C4109","HDMI_5V","HDMI_DDC_SCL")
res("R603","27 kOhm 1% 0402","0402WGF2702TCE","C25771","3V3","HDMI_CEC"); res("R604","100 kOhm 1% 0402","0402WGF1003TCE","C25741","HDMI_HPD",GND)
# ---------- checks ----------
err=[]
HIER6={k:"sheet 5" for k in ("TMDS_CLK_P","TMDS_CLK_N","TMDS_D0_P","TMDS_D0_N","TMDS_D1_P","TMDS_D1_N","TMDS_D2_P","TMDS_D2_N","HDMI_DDC_SDA","HDMI_DDC_SCL","HDMI_CEC","HDMI_HPD")}
GLOBALS={GND,"3V3","5V_PORT","V_HV","1V15_CORE","1V2_VIDEO"}
comps=G["comps"]
for k,n in collections.Counter(x["ref"] for x in comps6).items():
    if n>1 or k in comps: err.append("duplicate ref "+k)
nets=collections.defaultdict(list)
for x in comps6:
    for p,(n,net) in x["pins"].items():
        if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
for net,nd in nets.items():
    if len(nd)<2 and net not in HIER6 and net not in GLOBALS: err.append(f"{net} one node {nd}")
for x in comps6:
    lib,name=x["fp"].split(":"); path=f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
    if not os.path.exists(path): err.append("no footprint "+x["fp"]); continue
    have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
    if set(x["pins"])!=have: err.append(f'{x["ref"]} {x["fp"]}: pins {sorted(set(x["pins"])^have)}')
# Every TMDS and control net must touch J6 and a clamp
for net in HIER6:
    r={p.split(".")[0] for p in nets[net]}
    if "J6" not in r or not r&{"U33","U40","U41"}: err.append(f"{net} misses J6 or ESD: {r}")
if err: sys.exit("\n".join(err))
# ---------- tables ----------
NLDIR=os.path.join(HERE,"..","netlists")
with open(os.path.join(NLDIR,"sheet6_hdmi_out.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
    for x in comps6:
        for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
o=["# Sheet 6: hdmi_out connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint |\n|---|---|---|---|---|")
for x in comps6: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} |')
open(os.path.join(NLDIR,"tables_sheet6.md"),"w").write("\n".join(o)+"\n")
# ---------- connect to the drawing engine ----------
for x in comps6: comps[x["ref"]]=x
G["SHEET_UUID"][S6]=str(uuid.uuid5(G["NS"],S6)); G["HIER"][S6]=HIER6
for x in comps6:
    for p,(n,net) in x["pins"].items(): G["NODECOUNT"][(S6,net)]=G["NODECOUNT"].get((S6,net),0)+1
_short=G["short"]; SH={"J6":"HDMI type A","U33":"TPD4E02B04","U40":"TPD4E02B04","U41":"TPD4E05U06","F601":"200mA"}
G["short"]=lambda c:SH.get(c["ref"]) or _short(c)
_mfr=G["NL"]["mfr"]; MF={x["mpn"]:x["mfr"] for x in comps6}
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
G["COL"][:0]=[(r'^HDMI_5V',(170,70,120))]
G["SEQ"][0]=max(G["SEQ"][0],600)
# ---------- drawing ----------
F=Sheet(S6,"A3","Sheet 6: hdmi_out")
F.place("J6",53.34,76.2,0,txt=(38.1,35.56,38.1,38.1))
F.auto("J6")
F.box(12.7,12.7,104.14,127.0,"J6 HDMI type A",(170,40,120))
X1,X2=134.62,180.34
for ref,x,y in (("U33",X1,40.64),("U40",X2,40.64),("U41",X1,76.2)):
    F.place(ref,x,y,0,txt=(x-10.16,r2(y-11.43),x+1.27,r2(y-11.43))); F.auto(ref)
F.box(106.68,12.7,198.12,99.06,"ESD at J6, before any via",(190,60,120))
F.text("U33, U40: 3.6 V, 0.25 pF on TMDS. U41: 5.5 V on DDC, CEC, HPD.",109.22,96.52,1.27,False)
F.bank(["F601","C601","R601","R602",None,"R603","R604"],213.36,45.72,pitch=17.78)
t_,_b=F.vpins("R602"); q_=F.pinpos("R602",t_); a_=(q_[0],r2(q_[1]-2.54)); e_=(q_[0],r2(q_[1]-5.08)); F.wire(a_,e_,"HDMI_5V"); F.flag(e_)
F.box(200.66,12.7,347.98,99.06,"HDMI 5V, DDC and CEC pull-ups, HPD pull-down",(0,120,120))
F.text("5V_PORT 5.145 V, PTC 4.5 Ohm max: 4.9 V at 55 mA. Pin 44 and DDC are 5 V tolerant.",203.2,93.98,1.27,False)
open(os.path.join(OUT,"hdmi_out.kicad_sch"),"w").write(F.write(uuid_=str(uuid.uuid5(G["NS"],"file6"))).replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet6.py"))
e=json.load(open(os.path.join(OUT,"expected.json")))
for x in comps6:
    for p,(n,net) in x["pins"].items():
        if net==NC: e["nc"].append(f'{x["ref"]}.{p}'); continue
        name=net if net in GLOBALS else ("/"+net if net in HIER6 else f"/{S6}/{net}")
        e["nets"][name]=sorted(set(e["nets"].get(name,[]))|{f'{x["ref"]}.{p}'})
e["refs"]=sorted(comps)
json.dump(e,open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheet 6 written;",len(comps6),"parts;",len(F.items),"items")
