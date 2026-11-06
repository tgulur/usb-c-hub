#!/usr/bin/env python3
"""Sheets 8 (usb_c_out), 9 (usb_a_out), 10 (ethernet) and the final root. Runs gen_sheet7.py to the same folder first.
Usage: gen_sheet8_10.py <output folder>"""
import os,sys,re,runpy,uuid,csv,json,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
sys.argv=["gen_sheet7.py",OUT]
T=runpy.run_path(os.path.join(HERE,"gen_sheet7.py"))
G=T["G"]; Sheet=T["Sheet"]; r2=G["r2"]; comps=G["comps"]; PORTNETS=T["PORTNETS"]
S1,S2,S3,S4,S5,S6,S7=G["S1"],G["S2"],"power_rails","upstream_port","video_bridge","hdmi_out","usb_hub"; S8,S9,S10="usb_c_out","usb_a_out","ethernet"
GND,NC,V33,V5="GND","NC","3V3","5V_PORT"; OUTL="usb-c-hub-out:"; PT="usb-c-hub-ports:"; LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
UR,SA="Uni-Royal","Samsung Electro-Mechanics"
R02,C02="Resistor_SMD:R_0402_1005Metric","Capacitor_SMD:C_0402_1005Metric"
RES={"100k":("100 kOhm 1% 0402","0402WGF1003TCE","C25741",R02),"10k":("10 kOhm 1% 0402","0402WGF1002TCE","C25744",R02),"200k":("200 kOhm 1% 0402","0402WGF2003TCE","C25764",R02),"1k":("1 kOhm 1% 0402","0402WGF1001TCE","C11702",R02),
     "24k9":("24.9 kOhm 1% 0402","RC0402FR-0724K9L","C138027",R02),"2k49":("2.49 kOhm 1% 0402","0402WGF2491TCE","C25884",R02),"15k":("15 kOhm 1% 0402","0402WGF1502TCE","C25756",R02),"4k7":("4.7 kOhm 1% 0402","0402WGF4701TCE","C25900",R02),"910k":("910 kOhm 1% 0402","0402WGF9103TCE","C25800",R02),"499k":("499 kOhm 1% 0402","RC0402FR-07499KL","C137971",R02),"0R8":("0 Ohm 0805","0805W8F0000T5E","C17477","Resistor_SMD:R_0805_2012Metric"),"1M12":("1 MOhm 1% 1206","1206W4F1004T5E","C17927","Resistor_SMD:R_1206_3216Metric")}
CAP={"100n":("100 nF 16V X7R 0402","CL05B104KO5NNNC","C1525",C02,SA),"10u":("10 uF 25V X5R 0603","CL10A106MA8NRNC","C96446","Capacitor_SMD:C_0603_1608Metric",SA),"1u":("1 uF 25V X5R 0402","CL05A105KA5NQNC","C52923",C02,SA),
     "27p":("27 pF 50V C0G 0402","0402CG270J500NT","C1557",C02,"FH"),"150u":("150 uF 6.3V tantalum","T520B157M006ATE035","C212682","Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B","KEMET"),"4n7":("4.7 nF 2kV X7R 1206","1206B472K202NT","C41017","Capacitor_SMD:C_1206_3216Metric","FH")}
class Part:
    def __init__(s,sheet): s.sheet=sheet; s.c=[]
    def add(s,ref,value,mpn,fab,fp,sym,mfr,pins,**k): s.c.append(dict(sheet=s.sheet,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins,**k))
    def res(s,ref,val,a,b,**k):
        t=RES[val]; s.add(ref,t[0],t[1],t[2],t[3],"",UR if not t[1].startswith("RC") else "YAGEO",{"1":("1",a),"2":("2",b)},**k)
    def cap(s,ref,kind,a,b=GND):
        t=CAP[kind]; s.add(ref,t[0],t[1],t[2],t[3],"",t[4],{"1":("1",a),"2":("2",b)})
    def esd(s,ref,kind,nets):
        mpn,fab,val,nm={"02":("TPD4E02B04DQAR","C106794","10 Gbps ESD array",("IO1","IO2","IO3","IO4")),"05":("TPD4E05U06DQAR","C138714","5.5V ESD array",("D1+","D1-","D2+","D2-"))}[kind]
        p={"3":("GND",GND),"8":("GND",GND),"6":("NC",NC),"7":("NC",NC),"9":("NC",NC),"10":("NC",NC)}
        for num,n,net in zip(("1","2","4","5"),nm,nets): p[num]=(n,net)
        s.add(ref,val,mpn,fab,"Package_SON:USON-10_2.5x1.0mm_P0.5mm",PT+("TPD4E02B04" if kind=="02" else "TPD4E05U06"),"Texas Instruments",p)
def named(d): return {k:(k,v) for k,v in d.items()}
# ================== Sheet 8 parts ==================
P8=Part(S8); I2C=("I2C_SYS_SCL","I2C_SYS_SDA")
C8={"C1":dict(j="J2",mx="U4",sw="U14",nand="U47",nor="U48",e1="U19",e2="U20",e3="U21",n=800),
    "C2":dict(j="J3",mx="U5",sw="U15",nand="U51",nor="U52",e1="U22",e2="U23",e3="U24",n=850)}
CCEN="USBC_ENN_CC"
LG=lambda P,ref,val,mpn,fab,mfr,sym,pn: P.add(ref,val,mpn,fab,"Package_TO_SOT_SMD:SOT-23-5","74xGxx:"+sym,mfr,pn)
for nm,q in C8.items():
    n=q["n"]; c=lambda k:f"C{n+k}"; r=lambda k:f"R{n+k}"; N=lambda t:f"{nm}_{t}"
    pins={p:("GND",GND) for p in ("A1","A12","B1","B12","SH")}
    pins.update({p:("VBUS",N("VBUS")) for p in ("A4","A9","B4","B9")})
    pins.update({"A5":("CC1",N("CC1")),"B5":("CC2",N("CC2")),"A6":("D+",f"USB2_{nm}_P"),"B6":("D+",f"USB2_{nm}_P"),"A7":("D-",f"USB2_{nm}_N"),"B7":("D-",f"USB2_{nm}_N"),"A8":("SBU1",NC),"B8":("SBU2",NC),
      "A2":("TX1+",N("TX1_P")),"A3":("TX1-",N("TX1_N")),"B2":("TX2+",N("TX2_P")),"B3":("TX2-",N("TX2_N")),"B11":("RX1+",N("RX1_P")),"B10":("RX1-",N("RX1_N")),"A11":("RX2+",N("RX2_P")),"A10":("RX2-",N("RX2_N"))})
    P8.add(q["j"],"USB-C receptacle, downstream port","1054500101","C134092","Connector_USB:USB_C_Receptacle_Molex_105450-0101","Connector:USB_C_Receptacle","Molex",pins)
    P8.esd(q["e1"],"02",(N("TX1_P"),N("TX1_N"),N("RX1_P"),N("RX1_N"))); P8.esd(q["e2"],"02",(N("TX2_P"),N("TX2_N"),N("RX2_P"),N("RX2_N")))
    P8.esd(q["e3"],"05",(N("CC1"),N("CC2"),f"USB2_{nm}_P",f"USB2_{nm}_N"))
    # GPIO mode (ADDR open), TI SLLSES1E figure 7-2. Hub side TX caps are on sheet 7; RX is biased by the hub receiver.
    P8.add(q["mx"],"USB-C CC logic and 10 Gbps 2:1 mux","HD3SS3220IRNHR","C701817","Package_DFN_QFN:Texas_RNH0030A_WQFN-30-1EP_2.5x4.5mm_P0.4mm_EP1.2x3.2mm",OUTL+"HD3SS3220","Texas Instruments",named({
      "6":f"USB3_{nm}_TX_P","7":f"USB3_{nm}_TX_N","9":f"USB3_{nm}_RX_P","10":f"USB3_{nm}_RX_N","4":N("PORT"),"3":N("CURMODE"),"22":NC,"29":CCEN,"12":GND,"5":N("VBDET"),"25":NC,"26":NC,
      "17":N("TX1_P"),"16":N("TX1_N"),"15":N("RX1_P"),"14":N("RX1_N"),"21":N("TX2_P"),"20":N("TX2_N"),"19":N("RX2_P"),"18":N("RX2_N"),"2":N("CC1"),"1":N("CC2"),"27":N("ID"),"11":N("DIR"),"23":N("INT"),"24":N("VCFLT"),"30":V5,"8":V33,"13":GND,"28":GND,"31":GND}))
    P8.cap(c(0),"100n",V5); P8.cap(c(1),"10u",V5); P8.cap(c(2),"100n",V33)
    P8.res(r(0),"4k7",V5,N("PORT")); P8.res(r(1),"499k",V5,N("CURMODE")); P8.res(r(2),"910k",N("VBUS"),N("VBDET"))
    P8.res(r(3),"200k",V33,N("ID")); P8.res(r(4),"200k",V33,N("DIR")); P8.res(r(5),"200k",V5,N("INT")); P8.res(r(6),"200k",V5,N("VCFLT"))
    LG(P8,q["nand"],"2-input NAND","74LVC1G00W5-TP","C52098152","Tech Public","74LVC1G00",named({"1":f"PRT_CTL_{nm}","2":"PORT_SHED_N","4":N("NOK"),"5":V33,"3":GND}))
    LG(P8,q["nor"],"2-input NOR","74LVC1G02W5-TP","C52098151","Tech Public","74LVC1G02",named({"1":N("NOK"),"2":N("ID"),"4":N("EN"),"5":V33,"3":GND}))
    P8.cap(c(3),"100n",V33); P8.cap(c(4),"100n",V33)
    P8.add(q["sw"],"Port switch, 1.61-1.80 A limit","TPS2553DBVR","C55266","Package_TO_SOT_SMD:SOT-23-6",OUTL+"TPS2553","Texas Instruments",named({"1":V5,"3":N("EN"),"6":N("VBUS"),"4":f"PRT_CTL_{nm}","5":N("ILIM"),"2":GND}))
    P8.res(r(7),"15k",N("ILIM"),GND); P8.cap(c(5),"100n",V5); P8.cap(c(6),"10u",N("VBUS")); P8.res(r(8),"10k",N("VBUS"),GND)
# ENn_CC held high until both rails are up: TI figure 6-3, because DIR is pulled to 3V3
P8.add("Q5","N-MOSFET, ENn_CC delay","2N7002K","C22379475","Package_TO_SOT_SMD:SOT-23",OUTL+"2N7002K","hongjiacheng",{"1":("G","USBC_CC_DLY"),"3":("D",CCEN),"2":("S",GND)})
P8.res("R899","100k",V33,"USBC_CC_DLY"); P8.cap("C899","1u","USBC_CC_DLY")
# ================== Sheet 9 parts ==================
P9=Part(S9)
A9={"A1":dict(j="J4",sw="U16",e1="U25",e2="U26",n=900,**{"and":"U53"}),"A2":dict(j="J5",sw="U37",e1="U27",e2="U28",n=950,**{"and":"U54"})}
for nm,q in A9.items():
    n=q["n"]; c=lambda k:f"C{n+k}"; r=lambda k:f"R{n+k}"; N=lambda t:f"{nm}_{t}"
    P9.add(q["j"],"USB 3 type A receptacle","U-A-39SS-W-1","C2689987",OUTL+"USB_A_Hroparts_U-A-39SS-W-1",OUTL+"USB_A3","Korean Hroparts",{"1":("VBUS",N("VBUS")),"2":("D-",f"USB2_{nm}_N"),"3":("D+",f"USB2_{nm}_P"),"4":("GND",GND),"5":("SSRX-",f"USB3_{nm}_RX_N"),"6":("SSRX+",f"USB3_{nm}_RX_P"),"7":("GND",GND),"8":("SSTX-",f"USB3_{nm}_TX_N"),"9":("SSTX+",f"USB3_{nm}_TX_P"),"10":("SHIELD",GND),"11":("SHIELD",GND)})
    P9.esd(q["e1"],"02",(f"USB3_{nm}_TX_P",f"USB3_{nm}_TX_N",f"USB3_{nm}_RX_P",f"USB3_{nm}_RX_N")); P9.esd(q["e2"],"05",(f"USB2_{nm}_P",f"USB2_{nm}_N",NC,NC))
    P9.add(q["sw"],"Port switch, 0.9 A minimum limit","TPS2553DBVR","C55266","Package_TO_SOT_SMD:SOT-23-6",OUTL+"TPS2553","Texas Instruments",named({"1":V5,"3":N("EN"),"6":N("VBUS"),"4":f"PRT_CTL_{nm}","5":N("ILIM"),"2":GND}))
    LG(P9,q["and"],"2-input AND","74LVC1G08GV","C19829591","Tech Public","74LVC1G08",named({"1":f"PRT_CTL_{nm}","2":"PORT_SHED_N","4":N("EN"),"5":V33,"3":GND}))
    P9.res(r(0),"24k9",N("ILIM"),GND); P9.cap(c(0),"100n",V5); P9.cap(c(1),"150u",N("VBUS")); P9.cap(c(2),"100n",N("VBUS")); P9.cap(c(3),"100n",V33)
# ================== Sheet 10 parts ==================
P10=Part(S10); N10=lambda t:f"U8_{t}"
P10.add("U8","USB 3.0 to gigabit Ethernet","RTL8153B-VB-CG","C2802072","Package_DFN_QFN:QFN-40-1EP_5x5mm_P0.4mm_EP3.6x3.6mm",OUTL+"RTL8153B","Realtek",named({
 "18":"USB2_ETH_P","17":"USB2_ETH_N","16":"USB3_ETH_TX_P","15":"USB3_ETH_TX_N","13":N10("TX_P"),"12":N10("TX_N"),"28":N10("REGOUT"),"25":N10("ENSWREG"),"38":N10("RSET"),"21":V5,"27":V5,"22":N10("UPS"),"35":N10("XI"),"36":N10("XO"),
 "1":N10("MDI0_P"),"2":N10("MDI0_N"),"4":N10("MDI1_P"),"5":N10("MDI1_N"),"6":N10("MDI2_P"),"7":N10("MDI2_N"),"9":N10("MDI3_P"),"10":N10("MDI3_N"),"32":N10("LED0"),"30":N10("LED1"),"24":N10("LED2"),"31":NC,
 "3":N10("1V0"),"8":N10("1V0"),"37":N10("1V0"),"34":N10("1V0"),"14":N10("1V0"),"19":N10("1V0"),"11":N10("3V3"),"39":N10("3V3"),"40":N10("3V3"),"20":N10("3V3"),"23":N10("3V3"),"33":N10("3V3"),"26":N10("3V3"),"29":GND,"41":GND}))
P10.add("Y2","25 MHz crystal 20 pF, +/-20 ppm","X322525MSB4SI","C13740","Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm","usb-c-hub-video:Crystal_4P","YXC",{"1":("1",N10("XI")),"3":("3",N10("XO")),"2":("GND",GND),"4":("GND",GND)})
for i in range(1001,1006): P10.cap(f"C{i}","100n",N10("1V0"))
P10.cap("C1006","10u",N10("1V0"))
for i in range(1007,1014): P10.cap(f"C{i}","100n",N10("3V3"))
P10.cap("C1014","10u",N10("3V3"))
P10.cap("C1015","100n",N10("UPS")); P10.cap("C1016","27p",N10("XI")); P10.cap("C1017","27p",N10("XO")); P10.cap("C1018","10u",V5); P10.cap("C1019","100n",V5)
P10.cap("C1020","100n",N10("TX_P"),"USB3_ETH_RX_P"); P10.cap("C1021","100n",N10("TX_N"),"USB3_ETH_RX_N")
for i,k in enumerate((1,2,3,4)): P10.cap(f"C{1022+i}","100n",f"J7_CT{k}")
P10.cap("C1026","4n7","CHASSIS",GND)
P10.res("R1001","0R8",N10("REGOUT"),N10("1V0")); P10.res("R1002","10k",N10("ENSWREG"),GND); P10.res("R1003","10k",V33,N10("ENSWREG"),dnp=True); P10.res("R1004","2k49",N10("RSET"),GND)
P10.res("R1005","1k","J7_GRN",N10("LED0")); P10.res("R1006","1k","J7_ORN",N10("LED1")); P10.res("R1007","1k","J7_YEL",N10("LED2"))
P10.res("R1008","1M12","CHASSIS",GND); P10.res("R1009","100k",V33,"PRT_CTL_ETH")
P10.add("L1001","2.2 uH 3A, switching mode option","ZBJTC322512-2R2MT","C49340442","Inductor_SMD:L_1210_3225Metric","","DMBJ",{"1":("1",N10("REGOUT")),"2":("2",N10("1V0"))},dnp=True)
P10.add("J7","RJ45 gigabit magjack","J0G-0001NL","C5157158",OUTL+"RJ45_Pulse_J0G-0001NL",OUTL+"J0G-0001NL","Pulse",named({"11":N10("MDI0_P"),"10":N10("MDI0_N"),"12":"J7_CT1","4":N10("MDI1_P"),"5":N10("MDI1_N"),"6":"J7_CT2","3":N10("MDI2_P"),"2":N10("MDI2_N"),"1":"J7_CT3","8":N10("MDI3_P"),"9":N10("MDI3_N"),"7":"J7_CT4","16":V33,"17":"J7_GRN","15":"J7_ORN","14":V33,"13":"J7_YEL","18":"CHASSIS","19":"CHASSIS"}))
# ---------- hierarchy and checks ----------
HIER8={"PORT_SHED_N":"sheet 2"}
for nm in C8:
    for n in (f"USB2_{nm}_P",f"USB2_{nm}_N",f"USB3_{nm}_TX_P",f"USB3_{nm}_TX_N",f"USB3_{nm}_RX_P",f"USB3_{nm}_RX_N",f"PRT_CTL_{nm}"): HIER8[n]="sheet 7"
HIER9={n:"sheet 7" for nm in A9 for n in (f"USB2_{nm}_P",f"USB2_{nm}_N",f"USB3_{nm}_TX_P",f"USB3_{nm}_TX_N",f"USB3_{nm}_RX_P",f"USB3_{nm}_RX_N",f"PRT_CTL_{nm}")}
HIER9["PORT_SHED_N"]="sheet 2"
HIER10={n:"sheet 7" for n in ("USB2_ETH_P","USB2_ETH_N","USB3_ETH_TX_P","USB3_ETH_TX_N","USB3_ETH_RX_P","USB3_ETH_RX_N","PRT_CTL_ETH")}
GLOBALS={GND,V33,V5,"V_HV","1V15_CORE","1V2_VIDEO"}
err=[]; ALL=[(S8,P8,HIER8),(S9,P9,HIER9),(S10,P10,HIER10)]
PROJ={"usb-c-hub-out":os.path.join(ROOT,"lib","usb-c-hub-out.pretty")}
seen=set(comps)
for sh,P,H_ in ALL:
    nets=collections.defaultdict(list)
    for x in P.c:
        if x["ref"] in seen: err.append("duplicate ref "+x["ref"])
        seen.add(x["ref"])
        for p,(n,net) in x["pins"].items():
            if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
        lib,name=x["fp"].split(":"); path=os.path.join(PROJ[lib],name+".kicad_mod") if lib in PROJ else f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
        if not os.path.exists(path): err.append("no footprint "+x["fp"]); continue
        have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
        if set(x["pins"])!=have: err.append(f'{x["ref"]} {x["fp"]}: pins {sorted(set(x["pins"])^have)}')
    for net,nd in nets.items():
        if len(nd)<2 and net not in H_ and net not in GLOBALS: err.append(f"{sh} {net} one node {nd}")
    NLDIR=os.path.join(HERE,"..","netlists")
    with open(os.path.join(NLDIR,f"{sh}.csv"),"w",newline="") as f:
        w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
        for x in P.c:
            for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
    o=[f"# {sh} connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
    for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
    o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint | Fit |\n|---|---|---|---|---|---|")
    for x in P.c: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} | {"DNP" if x.get("dnp") else "Yes"} |')
    open(os.path.join(NLDIR,f"tables_{sh}.md"),"w").write("\n".join(o)+"\n")
if err: sys.exit("\n".join(err))
# ---------- connect to the drawing engine ----------
SH={"U4":"HD3SS3220","U5":"HD3SS3220","U14":"TPS2553","U15":"TPS2553","U16":"TPS2553","U37":"TPS2553","Q5":"2N7002K","U53":"74LVC1G08","U54":"74LVC1G08","L1001":"2.2uH","U8":"RTL8153B-VB","J2":"USB-C port 2","J3":"USB-C port 3","J4":"USB-A port 4","J5":"USB-A port 5","J7":"J0G-0001NL","Y2":"25MHz 20pF","U47":"74LVC1G00","U51":"74LVC1G00","U48":"74LVC1G02","U52":"74LVC1G02"}
for u in ("U19","U20","U22","U23","U25","U27"): SH[u]="TPD4E02B04"
for u in ("U21","U24","U26","U28"): SH[u]="TPD4E05U06"
_short=G["short"]; G["short"]=lambda c:SH.get(c["ref"]) or ("150uF 6.3V" if "150 uF" in c["value"] else "4.7nF 2kV" if "4.7 nF" in c["value"] else _short(c))
_mfr=G["NL"]["mfr"]; MF={}
for sh,P,H_ in ALL:
    G["SHEET_UUID"][sh]=str(uuid.uuid5(G["NS"],sh)); G["HIER"][sh]=H_
    for x in P.c:
        comps[x["ref"]]=x; MF[x["mpn"]]=x["mfr"]
        for p,(n,net) in x["pins"].items(): G["NODECOUNT"][(sh,net)]=G["NODECOUNT"].get((sh,net),0)+1
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
G["LIBTXT"]["usb-c-hub-out"]=open(os.path.join(ROOT,"lib","usb-c-hub-out.kicad_sym")).read()
G["COL"][:0]=[(r'^(C[12]|A[12])_(TX|RX|DTX|URX|MTX|MRX)',(150,70,20)),(r'^(C[12]|A[12])_CC',(120,60,170)),(r'^(C[12]|A[12])_VBUS',(170,70,120)),(r'^PORT_SHED',(30,130,60)),(r'^(C[12]|A[12])_',(90,90,90)),
 (r'^USB3_(ETH|C|A)|^U8_TX',(150,70,20)),(r'^U8_MDI',(0,120,120)),(r'^U8_(1V0|3V3|UPS|REGOUT)',(0,130,90)),(r'^(U8|J7)_',(90,90,90)),(r'^CHASSIS',(110,90,50))]
G["SEQ"][0]=max(G["SEQ"][0],800)
# ---------- Sheet 8 drawing ----------
D8=Sheet(S8,"A2","Sheet 8: usb_c_out, hub ports 2 and 3")
def cport(nm,q,y0):
    n=q["n"]; N=lambda t:f"{nm}_{t}"; cc=lambda k:f"C{n+k}"; rr=lambda k:f"R{n+k}"
    D8.place(q["j"],33.02,r2(y0+55.88),0,txt=(17.78,r2(y0+22.86),17.78,r2(y0+25.4))); D8.auto(q["j"])
    D8.box(12.7,r2(y0),88.9,r2(y0+96.52),f"{q['j']} USB-C, hub port {'2' if nm=='C1' else '3'}",(170,70,120))
    X=114.3
    for ref,yy in ((q["e1"],22.86),(q["e2"],55.88)):
        D8.place(ref,X,r2(y0+yy),0,txt=(r2(X-10.16),r2(y0+yy-11.43),r2(X+1.27),r2(y0+yy-11.43))); D8.auto(ref)
    D8.place(q["e3"],X,r2(y0+88.9),0,txt=(r2(X-10.16),r2(y0+77.47),r2(X+1.27),r2(y0+77.47))); D8.auto(q["e3"])
    D8.box(91.44,r2(y0),134.62,r2(y0+110.49),"ESD at the connector",(190,60,120))
    UX=214.63; UY=r2(y0+45.72)
    D8.place(q["mx"],UX,UY,0,txt=(r2(UX-5.08),r2(UY-12.7),r2(UX-5.08),r2(UY-10.16)))
    D8.auto(q["mx"],skip=("30","8"))
    D8.top_caps(q["mx"],["30"],V5,[cc(0),cc(1)],side=-1)
    D8.top_caps(q["mx"],["8"],V33,[cc(2)])
    D8.bank([rr(0),rr(1),rr(2),None,rr(3),rr(4),rr(5),rr(6)],303.53,r2(y0+25.4),pitch=12.7)
    D8.box(137.16,r2(y0),411.48,r2(y0+76.2),f"{q['mx']} HD3SS3220: DFP, GPIO mode (ADDR open), 1.5 A by {rr(1)}, VCONN from 5V_PORT",(150,70,20))
    GX=r2(165.1); GY=r2(y0+104.14)
    D8.place(q["nand"],GX,GY,0,txt=(r2(GX-12.7),r2(GY-8.89),r2(GX-12.7),r2(GY-6.35))); D8.auto(q["nand"],skip=("5",)); D8.top_caps(q["nand"],["5"],V33,[cc(3)],rise=5.08)
    NX=r2(GX+50.8)
    D8.place(q["nor"],NX,GY,0,txt=(r2(NX-12.7),r2(GY-8.89),r2(NX-12.7),r2(GY-6.35))); D8.auto(q["nor"],skip=("5",)); D8.top_caps(q["nor"],["5"],V33,[cc(4)],rise=5.08)
    SX_=r2(GX+111.76)
    D8.place(q["sw"],SX_,GY,0,txt=(r2(SX_-17.78),r2(GY+7.62),r2(SX_-17.78),r2(GY+10.16))); D8.auto(q["sw"],skip=("1","5","6")); D8.top_caps(q["sw"],["1"],V5,[cc(5)],rise=7.62)
    D8.branch(q["sw"],"5",[(5.08,[],[rr(7)])])
    D8.branch(q["sw"],"6",[(17.78,[],[cc(6)]),(30.48,[],[rr(8)])])
    D8.box(137.16,r2(y0+78.74),411.48,r2(y0+124.46),f"{q['sw']} TPS2553: 1.61-1.80 A by {rr(7)} 15k. EN = PRT_CTL AND PORT_SHED_N AND NOT ID",(170,70,120))
cport("C1",C8["C1"],12.7); cport("C2",C8["C2"],146.05)
# Shared ENn_CC delay
QX,QY=66.04,r2(146.05+143.51)
D8.place("Q5",QX,QY,0,txt=(r2(QX-5.08),r2(QY-8.89),r2(QX+1.27),r2(QY-8.89))); D8.auto("Q5")
D8.bank(["R899","C899"],114.3,r2(QY-5.08),pitch=13.97)
D8.box(12.7,r2(QY-16.51),134.62,r2(QY+20.32),"Q5: ENn_CC high until both rails are up",(90,90,90))
D8.text("Non-failsafe DIR is pulled to 3V3 and 3V3 can rise before 5V_PORT: TI figure 6-3.",15.24,r2(QY+17.78),1.27,False)
D8.text("TX caps are on sheet 7. RX is biased by the hub receiver. R808, R858 discharge VBUS after detach: TPS2553 has no discharge path.",137.16,r2(QY-11.43),1.5,False)
D8.text("Firmware only touches PORT_SHED_N. Orientation, 1.5 A and VBUS attach gating all work with no firmware.",137.16,r2(QY-6.35),1.5,False)
# ---------- Sheet 9 drawing ----------
D9=Sheet(S9,"A3","Sheet 9: usb_a_out, hub ports 4 and 5")
def aport(nm,q,y0):
    n=q["n"]
    D9.place(q["j"],35.56,r2(y0+30.48),0,txt=(27.94,r2(y0+12.7),27.94,r2(y0+15.24))); D9.auto(q["j"])
    D9.box(12.7,r2(y0),78.74,r2(y0+60.96),f"{q['j']} USB-A, hub port {'4' if nm=='A1' else '5'}",(170,70,120))
    X=106.68
    D9.place(q["e1"],X,r2(y0+22.86),0,txt=(r2(X-10.16),r2(y0+11.43),r2(X+1.27),r2(y0+11.43))); D9.auto(q["e1"])
    X2=154.94
    D9.place(q["e2"],X2,r2(y0+22.86),0,txt=(r2(X2-10.16),r2(y0+11.43),r2(X2+1.27),r2(y0+11.43))); D9.auto(q["e2"])
    D9.box(81.28,r2(y0),177.8,r2(y0+60.96),"ESD at the connector",(190,60,120))
    AX=198.12; SX_=236.22; SY_=r2(y0+27.94)
    D9.place(q["and"],AX,SY_,0,txt=(r2(AX-12.7),r2(SY_-8.89),r2(AX-12.7),r2(SY_-6.35))); D9.auto(q["and"],skip=("5",)); D9.top_caps(q["and"],["5"],V33,[f"C{n+3}"],rise=5.08)
    D9.place(q["sw"],SX_,SY_,0,txt=(r2(SX_-17.78),r2(SY_+7.62),r2(SX_-17.78),r2(SY_+10.16))); D9.auto(q["sw"],skip=("1","5","6")); D9.top_caps(q["sw"],["1"],V5,[f"C{n}"],rise=7.62)
    D9.branch(q["sw"],"5",[(5.08,[],[f"R{n}"])])
    D9.branch(q["sw"],"6",[(17.78,[],[f"C{n+1}"]),(30.48,[],[f"C{n+2}"])])
    D9.box(180.34,r2(y0),365.76,r2(y0+60.96),f"{q['sw']} TPS2553: limit at least 0.9 A, R{n} 24.9k. Bulk per port",(170,70,120))
aport("A1",A9["A1"],12.7); aport("A2",A9["A2"],78.74)
D9.text("TX and RX caps: none here. Sheet 7 has the hub TX caps; a USB-A device has its own. EN = PRT_CTL AND PORT_SHED_N; FAULT goes to PRT_CTL.",12.7,149.86,1.5,False)
# ---------- Sheet 10 drawing ----------
D10=Sheet(S10,"A2","Sheet 10: ethernet, hub port 1")
UX,UY=198.12,114.3
D10.place("U8",UX,UY,0,txt=(r2(UX-7.62),r2(UY-2.54),r2(UX-7.62),UY))
D10.auto("U8",skip=("3","8","37","34","14","19","11","39","40","20","23","33","26","22","35","36","25","28","38","21","27"))
D10.top_caps("U8",["3","8","37","34","14","19"],N10("1V0"),["C1001","C1002","C1003","C1004","C1005","C1006"],side=-1,flag=True)
D10.top_caps("U8",["11","39","40","20","23","33","26"],N10("3V3"),["C1007","C1008","C1009","C1010","C1011","C1012","C1013","C1014"])
D10.hang("U8","22",N10("UPS"),"C1015",dist=7.62)
v5=D10.pinpos("U8","21"); v27=D10.pinpos("U8","27"); st=r2(v5[0]-2.54)
D10.wire(v5,(st,v5[1]),V5); D10.wire((st,v5[1]),(st,v27[1]),V5); D10.power(G["RAILS"][V5],V5,(st,v5[1]))
D10.wire(v27,(r2(v27[0]-33.02),v27[1]),V5); D10.junction((st,v27[1]))
for r_,dd in (("C1018",20.32),("C1019",33.02)):
    xx=r2(v27[0]-dd); D10.chain(xx,v27[1],V5,[r_])
    if dd<33: D10.junction((xx,v27[1]))
D10.branch("U8","38",[(45.72,[],["R1004"])])
D10.branch("U8","28",[(58.42,[],["R1001"]),(71.12,[],["L1001"])])
D10.branch("U8","25",[(83.82,[("R1003",0)],["R1002"])])
pi,po=D10.pinpos("U8","35"),D10.pinpos("U8","36")
xb=r2(pi[0]-7.62); cx=r2(xb-7.62); xa=r2(xb-15.24); yc=r2(po[1]+7.62)
D10.place("Y2",cx,yc,0,txt=(r2(xa+1.27),r2(yc-5.08),r2(xa+1.27),r2(yc-2.54)))
D10.wire((xa,yc),D10.pinpos("Y2","1"),N10("XI")); D10.wire(D10.pinpos("Y2","3"),(xb,yc),N10("XO"))
D10.path_([pi,(xa,pi[1]),(xa,yc)],N10("XI")); D10.path_([po,(xb,po[1]),(xb,yc)],N10("XO"))
D10.place("C1016",xa,r2(yc+2.54),0,txt=(r2(xa-9.53),r2(yc+1.27),r2(xa-9.53),r2(yc+3.81))); D10.place("C1017",xb,r2(yc+2.54),0)
D10.junction((xa,yc)); D10.junction((xb,yc))
e=(r2(xa-2.54),pi[1]); D10.wire((xa,pi[1]),e,N10("XI")); D10.junction((xa,pi[1])); D10.label(e,N10("XI"),(-1,0))
e=(r2(xb+2.54),yc); D10.wire((xb,yc),e,N10("XO")); D10.label(e,N10("XO"),(1,0))
for q_ in (D10.pinpos("C1016","2"),D10.pinpos("C1017","2"),D10.pinpos("Y2","2")): D10.power("power:GND","GND",q_)
BX=38.1
D10.bank(["C1020","C1021",None,"R1009"],BX,r2(UY+50.8),pitch=13.97)
JX,JY=340.36,106.68
D10.place("J7",JX,JY,0,txt=(r2(JX-10.16),r2(JY-22.86),r2(JX-10.16),r2(JY-20.32))); D10.auto("J7",skip=("12","6","1","7","17","15","13","18","19"))
for pn_,c_,dd in (("7","C1025",7.62),("1","C1024",21.59),("6","C1023",35.56),("12","C1022",49.53)): D10.branch("J7",pn_,[(dd,[],[c_])])
for pn_,r_,dd in (("13","R1007",7.62),("15","R1006",20.32),("17","R1005",33.02)): D10.branch("J7",pn_,[(dd,[],[r_])])
D10.branch("J7","19",[(45.72,[],["C1026"]),(58.42,[],["R1008"])],extra=("18",))
D10.box(20.32,38.1,r2(JX+96.52),r2(UY+83.82),"U8 RTL8153B-VB: USB 3.0 to gigabit, port 1. J7 J0G-0001NL magjack",(0,120,120))
TX=r2(BX+55.88); TY=r2(UY+72.39)
D10.text("LDO mode: ENSWREG low (R1002), R1001 fitted. Buck mode: remove R1001 and R1002, fit L1001 2.2 uH and R1003. Never fit R1001 and L1001 together.",TX,TY,1.27,False)
D10.text("AVDD33 pin 20 and DVDD10_UPS are U8's own LDO outputs and feed only U8. RSET 2.49k, CT caps and L1001 approved by the owner; the rev 1.3 datasheet gives none of them.",TX,r2(TY+2.54),1.27,False)
D10.text("U3SSRX takes hub TX through sheet 7's caps. U3SSTX reaches hub RX through C1020, C1021. LEDs assume active-low drive.",TX,r2(TY+5.08),1.27,False)
for name,sheet,fn in ((S8,D8,"file8"),(S9,D9,"file9"),(S10,D10,"file10")):
    open(os.path.join(OUT,name+".kicad_sch"),"w").write(sheet.write(uuid_=str(uuid.uuid5(G["NS"],fn))).replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet8_10.py"))
# ================== Root ==================
R=Sheet("root","A2","USB-C hub: all 10 sheets")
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
SHARED=T["SHARED"]; HOSTS=T["HOSTS"]; S4R=T["S4R"]; S5L=T["S5L"]; TMDS=T["TMDS"]; S7L=T["S7L"]+["I2C_SYS_SCL","I2C_SYS_SDA"]
S2R=T["S2R"]+["PORT_SHED_N"]
S8L=[n for n in PORTNETS if "_C1" in n or "_C2" in n]+["PORT_SHED_N"]
S9L=[n for n in PORTNETS if "_A" in n]+["PORT_SHED_N"]; S10L=[n for n in PORTNETS if "_ETH" in n]
SX,SY=45.72,50.8; X4=281.94; XR=431.8
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,86.36,3,SHARED,S2R)
sheetblk(S3,45.72,114.3,63.5,20.32,4,[],["PORT_CURRENT_SENSE","PORT_RAIL_PG"])
sheetblk(S4,X4,SY,63.5,81.28,5,HOSTS,S4R)
sheetblk(S5,X4,157.48,63.5,71.12,6,S5L,TMDS)
sheetblk(S6,XR,SY,63.5,66.04,7,TMDS,[])
sheetblk(S7,XR,139.7,63.5,201.0,8,S7L,PORTNETS)
sheetblk(S8,45.72,172.72,63.5,120.0,9,S8L,[])
sheetblk(S9,177.8,172.72,63.5,76.2,10,S9L,[])
sheetblk(S10,177.8,274.32,63.5,45.72,11,S10L,[])
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(HOSTS):
    y=r2(SY+5.08+i*5.08); R.wire((241.3,y),(X4,y),n)
    if n in ("DP_HPD","VBUS_HOST"): R.label((251.46,y),n,(1,0))
stubs(241.3,SY,S2R,1,skip=HOSTS)
stubs(109.22,114.3,["PORT_CURRENT_SENSE","PORT_RAIL_PG"],1)
stubs(r2(X4+63.5),SY,S4R,1)
stubs(X4,157.48,S5L,-1); stubs(r2(X4+63.5),157.48,TMDS,1)
stubs(XR,SY,TMDS,-1); stubs(XR,139.7,S7L,-1); stubs(r2(XR+63.5),139.7,PORTNETS,1)
stubs(45.72,172.72,S8L,-1); stubs(177.8,172.72,S9L,-1); stubs(177.8,274.32,S10L,-1)
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID).replace("docs/schematic/gen_schematic.py","docs/schematic/gen_sheet8_10.py"))
e=json.load(open(os.path.join(OUT,"expected.json")))
for sh,P,H_ in ALL:
    for x in P.c:
        for p,(n,net) in x["pins"].items():
            if net==NC: e["nc"].append(f'{x["ref"]}.{p}'); continue
            name=net if net in GLOBALS else ("/"+net if net in H_ else f"/{sh}/{net}")
            e["nets"][name]=sorted(set(e["nets"].get(name,[]))|{f'{x["ref"]}.{p}'})
e["refs"]=sorted(comps)
json.dump(e,open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheets 8-10 written;",len(P8.c),len(P9.c),len(P10.c),"parts")
