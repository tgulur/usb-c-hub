#!/usr/bin/env python3
"""Sheet 3 (power_rails) and the new root. Runs gen_schematic.py to a temporary folder, then adds Sheet 3.
Integrity is checked by netlist and ERC, never by file bytes.
Usage: gen_sheet3.py <output folder>"""
import os,sys,re,runpy,hashlib,uuid,shutil,tempfile,csv,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,"..",".."))
OUT=os.path.abspath(sys.argv[1]); os.makedirs(OUT,exist_ok=True)
TMP=tempfile.mkdtemp()
sys.argv=["gen_schematic.py",TMP]
F=runpy.run_path(os.path.join(HERE,"gen_schematic.py"))
for f in ("power_input.kicad_sch","pd_controller.kicad_sch"):
    shutil.copy(os.path.join(TMP,f),os.path.join(OUT,f))
Sheet=F["Sheet"]; G=Sheet.wire.__globals__
S1,S2=G["S1"],G["S2"]; S3="power_rails"
GND,NC="GND","NC"
comps3=[]
def add(ref,value,mpn,fab,fp,sym,mfr,pins): comps3.append(dict(sheet=S3,ref=ref,value=value,mpn=mpn,fab=fab,fp=fp,sym=sym,mfr=mfr,pins=pins))
SZ={"0402":"1005","0603":"1608","0805":"2012"}
def pas(ref,val,mpn,fab,pkg,a,b,mfr):
    kind=ref[0]; lib,pre={"R":("Resistor_SMD","R"),"C":("Capacitor_SMD","C")}[kind]
    add(ref,val,mpn,fab,f"{lib}:{pre}_{pkg}_{SZ[pkg]}Metric","",mfr,{"1":("1",a),"2":("2",b)})
UR="Uni-Royal";SA="Samsung Electro-Mechanics";FJ="Fojan";YA="YAGEO";FH="FH"
def r(ref,val,a,b):
    t={"100k":("0402WGF1003TCE","C25741",UR),"10k":("0402WGF1002TCE","C25744",UR),"120k":("0402WGF1203TCE","C25750",UR),"36.5k":("FRC0402F3652TS","C49010116",FJ),
       "54.9k":("FRC0402F5492TS","C5126159",FJ),"49.9k":("RC0402FR-0749K9L","C137969",YA),"24.9k":("RC0402FR-0724K9L","C138027",YA),"33k":("0402WGF3302TCE","C25779",UR),
       "62k":("0402WGF6202TCE","C37825",UR),"68k":("0402WGF6802TCE","C36871",UR),"41.2k":("FRC0402F4122TS","C2998053",FJ),"13k":("FRC0402F1302TS","C2909319",FJ),
       "20k":("0402WGF2002TCE","C25765",UR),"76.8k":("0402WGF7682TCE","C26987",UR),"10R":("0402WGF100JTCE","C25077",UR)}[val]
    pas(ref,f"{val.replace('k',' kOhm').replace('R',' Ohm')} 1% 0402",t[0],t[1],"0402",a,b,t[2])
C={"10u25":("10 uF 25V X5R 0603","CL10A106MA8NRNC","C96446","0603",SA),"100n":("100 nF 50V X7R 0402","CL05B104KB54PNC","C307331","0402",SA),"4u7":("4.7 uF 25V X5R 0603","CL10A475KA8NQNC","C69335","0603",SA),
   "22u":("22 uF 25V X5R 0805","CL21A226MAQNNNE","C45783","0805",SA),"1u":("1 uF 25V X5R 0402","CL05A105KA5NQNC","C52923","0402",SA),"10n":("10 nF 50V X7R 0402","CL05B103KB5NNNC","C15195","0402",SA),
   "22n":("22 nF 50V X7R 0402","0402B223K500NT","C1532","0402",FH),"220p":("220 pF 50V C0G 0402","GRM1555C1H221JA01D","C71693","0402","Murata"),"22p":("22 pF 50V C0G 0402","0402CG220J500NT","C1555","0402",FH)}
def c(ref,k,a,b):
    v=C[k]; pas(ref,v[0],v[1],v[2],v[3],a,b,v[4])
def L(ref,val,mpn,fab,fp,mfr,a,b): add(ref,val,mpn,fab,fp,"",mfr,{"1":("1",a),"2":("2",b)})
# ---- U10 TPS552882: 5.15V port rail
PW="usb-c-hub-power:"
add("U10","36V buck-boost, port rail","TPS552882RPMR","C3188898",PW+"TI_RPM_VQFN-HR-26_4x3.5mm",PW+"TPS552882","Texas Instruments",{
 "1":("DR1L","Q4_G"),"2":("DR1H","Q3_G"),"3":("VIN","V_HV"),"4":("EN/UVLO","BB_EN"),"5":("PG","PORT_RAIL_PG"),"6":("~{CC}",NC),"7":("DITH/SYNC","BB_DITH"),"8":("FSW","BB_FSW"),
 "9":("PGND",GND),"24":("PGND",GND),"10":("AGND",GND),"11":("VOUT","PORT_RAW"),"26":("VOUT","PORT_RAW"),"12":("ISP","PORT_RAW"),"13":("ISN","5V_PORT"),"14":("FB","BB_FB"),"15":("MODE","BB_MODE"),
 "16":("CDC",NC),"17":("ILIM","BB_ILIM"),"18":("COMP","BB_COMP"),"19":("VCC","BB_VCC"),"20":("BOOT2","BB_BOOT2"),"21":("SW2","BB_SW2"),"25":("SW2","BB_SW2"),"22":("BOOT1","BB_BOOT1"),"23":("SW1","BB_SW1")})
FET=dict(fp="Package_TO_SOT_SMD:TDSON-8-1",sym="usb-c-hub:BSC010N04LS6")
def q(ref,d,g,s): add(ref,"40V 1 mOhm N-MOSFET, buck leg","BSC010N04LS6ATMA1","C7220836",FET["fp"],FET["sym"],"Infineon",{"1":("S",s),"2":("S",s),"3":("S",s),"4":("G",g),"5":("D",d)})
q("Q3","V_HV","Q3_G","BB_SW1"); q("Q4","BB_SW1","Q4_G",GND)
L("L1","4.7 uH 8.5A, Isat 13A, 12 mOhm","CMLO1040H4R7MTT","C439021","Inductor_SMD:L_APV_APH1040","Cybermax","BB_SW1","BB_SW2")
for x in ("C301","C302","C303","C304"): c(x,"10u25","V_HV",GND)
c("C305","100n","V_HV",GND); c("C306","4u7","BB_VCC",GND); c("C307","100n","BB_BOOT1","BB_SW1"); c("C308","100n","BB_BOOT2","BB_SW2")
for x in ("C309","C310","C311","C312"): c(x,"22u","PORT_RAW",GND)
pas("R301","10 mOhm 1% 1W shunt","WSL2512R0100FEA","C844901","0402","PORT_RAW","5V_PORT","Vishay"); comps3[-1]["fp"]="Resistor_SMD:R_2512_6332Metric"
for i in range(313,321): add(f"C{i}","330 uF 6.3V polymer tantalum","6TPB330ML","C236293","Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D","","Panasonic",{"1":("1","5V_PORT"),"2":("2",GND)})
c("C321","100n","5V_PORT",GND)
r("R302","120k","5V_PORT","BB_FB"); r("R303","36.5k","BB_FB",GND)
r("R304","100k","V_HV","BB_EN"); r("R305","54.9k","BB_EN",GND); r("R306","49.9k","BB_FSW",GND); r("R307","24.9k","BB_MODE",GND); r("R308","33k","BB_ILIM",GND)
c("C322","10n","BB_DITH",GND); r("R309","62k","BB_COMP","BB_COMPZ"); c("C323","22n","BB_COMPZ",GND); c("C324","220p","BB_COMP",GND); r("R310","10k","3V3","PORT_RAIL_PG")
# ---- U11 MP4572: 3.3V
add("U11","60V 2A buck, 3.3V logic","MP4572GQB-Z","C3187793",PW+"MPS_QFN-12_2.5x3mm",PW+"MP4572","MPS",{"1":("BST","MP_BST"),"2":("SW","MP_SW"),"3":("PG","MP_PG"),"4":("FB","MP_FB"),"5":("FREQ","MP_FREQ"),"6":("VCC","MP_VCC"),
 "7":("GND",GND),"9":("GND",GND),"10":("GND",GND),"8":("IN","MP_IN"),"11":("CCM/SYNCO",NC),"12":("EN","MP_EN")})
# OR-ing: U11 takes the higher of V_HV and 5V_PORT, so the FRS array carries 3V3 through a swap. EN divider moves too, or EN falls with V_HV.
for ref,src in (("D302","V_HV"),("D303","5V_PORT")):
    add(ref,"40V 5A Schottky, U11 input OR-ing","PMEG4050EP,115","C96235","Diode_SMD:D_SOD-128","","Nexperia",{"1":("K","MP_IN"),"2":("A",src)})
c("C330","4u7","MP_IN",GND); c("C331","100n","MP_IN",GND); c("C332","100n","MP_BST","MP_SW"); c("C333","1u","MP_VCC",GND)
r("R320","76.8k","MP_FREQ",GND)
L("L2","15 uH 3A, Isat 4A, 113 mOhm","APH0630T150M","C5349699","Inductor_SMD:L_APV_APH0630","APV","MP_SW","3V3")
c("C334","22u","3V3",GND); c("C335","22u","3V3",GND)
r("R321","41.2k","3V3","MP_FBT"); r("R322","13k","MP_FBT",GND); r("R323","20k","MP_FBT","MP_FB")
r("R324","100k","MP_IN","MP_EN"); r("R325","100k","MP_EN",GND)
add("D301","6.2V zener, EN clamp","BZT52C6V2","C19077403","Diode_SMD:D_SOD-123","","hongjiacheng",{"1":("K","MP_EN"),"2":("A",GND)})
r("R326","100k","3V3","MP_PG")
# ---- U12 1.15V, U38 1.2V
def buck(u,rail,net,en,rt,rb,fb,lx,cin,cout,cff,rtop,rbot,ld):
    add(u,f"3A synchronous buck, {rail}","TMI3113","C840538","Package_TO_SOT_SMD:TSOT-23-6",PW+"TMI3113","TMI",{"1":("EN",en),"2":("GND",GND),"3":("LX",lx),"4":("VIN","3V3"),"5":("PG",NC),"6":("FB",fb)})
    c(cin,"22u","3V3",GND); c(cout,"22u",net,GND); c(cff,"22p",net,fb); r(rtop,rt,net,fb); r(rbot,rb,fb,GND)
    L(ld,"2.2 uH 3A, Isat 4.2A, 58 mOhm","ZBJTC322512-2R2MT","C49340442","Inductor_SMD:L_1210_3225Metric","DMBJ",lx,net)
buck("U12","1.15V","1V15_CORE","MP_PG","62k","68k","B1_FB","B1_LX","C341","C342","C340","R330","R331","L3")
buck("U38","1.2V","1V2_VIDEO","B2_EN","68k","68k","B2_FB","B2_LX","C344","C345","C343","R332","R333","L4")
r("R334","100k","MP_PG","B2_EN"); c("C347","100n","B2_EN",GND)
# ---- U36 INA180A1
add("U36","Current sense amplifier, 20 V/V","INA180A1IDBVR","C122228","Package_TO_SOT_SMD:SOT-23-5","Amplifier_Current:INA180A1","Texas Instruments",{"1":("OUT","PORT_CURRENT_SENSE"),"2":("GND",GND),"3":("+","INA_P"),"4":("-","INA_N"),"5":("V+","3V3")})
r("R340","10R","PORT_RAW","INA_P"); r("R341","10R","5V_PORT","INA_N"); c("C350","100n","INA_P","INA_N"); c("C351","100n","3V3",GND)

# ---------- checks ----------
err=[]
LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
refs=collections.Counter(x["ref"] for x in comps3)
old=set(G["comps"])
for k,n in refs.items():
    if n>1 or k in old: err.append("duplicate ref "+k)
nets=collections.defaultdict(list)
HIER3={"PORT_CURRENT_SENSE":"to sheet 2 (U39 pin 9)","PORT_RAIL_PG":"to sheet 2 (U39 pin 10)"}
GLOBALS={"GND","3V3","5V_PORT","V_HV","1V15_CORE","1V2_VIDEO"}
for x in comps3:
    for p,(n,net) in x["pins"].items():
        if net!=NC: nets[net].append(f'{x["ref"]}.{p}')
for net,nd in nets.items():
    if len(nd)<2 and net not in HIER3 and net not in GLOBALS: err.append(f"{net} one node {nd}")
for x in comps3:
    fp=x["fp"]; lib,name=fp.split(":")
    path=os.path.join(ROOT,"lib","usb-c-hub-power.pretty",name+".kicad_mod") if lib=="usb-c-hub-power" else f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
    if not os.path.exists(path): err.append("no footprint "+fp); continue
    have=set(re.findall(r'\(pad "([^"]*)"',open(path).read()))-{""}
    if set(x["pins"])!=have: err.append(f'{x["ref"]} {fp}: pins {sorted(set(x["pins"])^have)}')
vout=1.2*(1+120/36.5); v33=0.8*(1+41.2/13); v115=0.6*(1+62/68); v12=0.6*(1+68/68)
print(f"VOUT {vout:.3f} V, 3V3 {v33:.3f} V, core {v115:.3f} V, bridge {v12:.3f} V, BB EN on {1.23*(1+100/54.9):.2f} V off {1.23*(1+100/54.9)-5e-6*100e3:.2f} V, ILIM {min(1,0.6*5.15)*330000/33000:.1f} A")
if not 5.13<vout<5.17: err.append("VOUT")
if not 1.09<v115<1.21 or not 1.14<v12<1.32: err.append("core rails")
if err: sys.exit("\n".join(err))
# ---------- output tables ----------
NLDIR=os.path.join(HERE,"..","netlists")
with open(os.path.join(NLDIR,"sheet3_power_rails.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part","footprint"])
    for x in comps3:
        for p,(n,net) in x["pins"].items(): w.writerow([x["ref"],p,n,net,x["value"],x["mpn"],x["fab"],x["fp"]])
o=["# Sheet 3: power_rails connection tables\n\n## Nets\n\n| Net | Connections |\n|---|---|"]
for net in sorted(nets,key=lambda n:(n==GND,n)): o.append(f"| {net} | {' '.join(nets[net])} |")
o.append("\n## Parts\n\n| Ref | Part | MPN | Fab part | Footprint |\n|---|---|---|---|---|")
for x in comps3: o.append(f'| {x["ref"]} | {x["value"]} | {x["mpn"]} | {x["fab"]} | {x["fp"]} |')
open(os.path.join(NLDIR,"tables_sheet3.md"),"w").write("\n".join(o)+"\n")

# ---------- connect to the frozen drawing engine ----------
comps=G["comps"]
for x in comps3: comps[x["ref"]]=x
G["SHEET_UUID"][S3]=str(uuid.uuid5(G["NS"],S3))
G["HIER"][S3]=HIER3
G["RAILS"].update({"1V15_CORE":"usb-c-hub-power:1V15_CORE","1V2_VIDEO":"usb-c-hub-power:1V2_VIDEO"})
G["LIBTXT"]["usb-c-hub-power"]=open(os.path.join(ROOT,"lib","usb-c-hub-power.kicad_sym")).read()
G["COL"][:0]=[(r'^(PORT_RAW|BB_SW|BB_BOOT)',(170,70,120)),(r'^(BB_|MP_|B[12]_)',(120,110,60)),(r'^1V',(0,130,90)),(r'^INA',(0,120,170)),(r'^PORT_RAIL',(30,130,60))]
for x in comps3:
    for p,(n,net) in x["pins"].items():
        G["NODECOUNT"][(S3,net)]=G["NODECOUNT"].get((S3,net),0)+1
_short,_schsym,_mfr=G["short"],G["schsym"],G["NL"]["mfr"]
SHORT={"U10":"TPS552882","U11":"MP4572","U12":"TMI3113","U38":"TMI3113","U36":"INA180A1","Q3":"BSC010N04LS6","Q4":"BSC010N04LS6","L1":"4.7uH","L2":"15uH","L3":"2.2uH","L4":"2.2uH","D301":"6.2V","D302":"PMEG4050EP","D303":"PMEG4050EP","R301":"10mR 1W"}
for i in range(313,321): SHORT[f"C{i}"]="330uF 6.3V"
G["short"]=lambda c:SHORT.get(c["ref"]) or _short(c)
G["schsym"]=lambda c:("Device:D_Zener_Small" if c["ref"]=="D301" else "Device:D_Schottky_Small" if c["ref"] in("D302","D303") else _schsym(c))
MF={x["mpn"]:x["mfr"] for x in comps3}
G["NL"]["mfr"]=lambda m:MF.get(m) or _mfr(m)
SEQ=G["SEQ"]; SEQ[0]=max(SEQ[0],200)

C_=Sheet(S3,"A2","Sheet 3: power_rails")
NETPIN_=G["NETPIN"]
r2=G["r2"]
def flag_on(ref):
    t,_=C_.vpins(ref); p=C_.pinpos(ref,t); a=(p[0],r2(p[1]-2.54)); e=(p[0],r2(p[1]-5.08)); C_.wire(a,e,None); C_.flag(e)
# --- Box A: TPS552882
UXA=132.08
C_.place("U10",UXA,66.04,0,txt=(r2(UXA-5.08),r2(66.04-5.08),r2(UXA-5.08),r2(66.04-2.54)))
C_.auto("U10",skip=("13","3","19","5","4","15","8","7","17","18","22","23","20","21","25"))
p=C_.pinpos("U10","13"); e=(r2(p[0]+17.78),p[1]); C_.wire(p,e,"5V_PORT"); C_.power(G["RAILS"]["5V_PORT"],"5V_PORT",e)
C_.top_caps("U10",["3"],"V_HV",["C301","C302","C303","C304","C305"],side=-1)
C_.top_caps("U10",["19"],"BB_VCC",["C306"])
# Left pins: lowest pin nearest, so no wire crosses a part. PG and EN reach up as well as down.
C_.branch("U10","18",[(7.62,[],["R309","C323"]),(22.86,[],["C324"])])
C_.branch("U10","17",[(35.56,[],["R308"])])
C_.branch("U10","7",[(48.26,[],["C322"])])
C_.branch("U10","8",[(60.96,[],["R306"])])
C_.branch("U10","15",[(73.66,[],["R307"])])
C_.branch("U10","4",[(86.36,["R304"],["R305"])])
C_.branch("U10","5",[(20.32,[("R310",0,1.27)],[])])
# Right pins: boot caps across their own pins
C_.bridge("U10","22","23","C307",20.32)
C_.bridge("U10","20","21","C308",35.56,extra=("25",))
QX=231.14
C_.place("Q3",QX,33.02,0,txt=(QX+5.08,27.94,QX+5.08,30.48))
C_.place("Q4",QX,50.8,0,txt=(QX+5.08,50.8,QX+5.08,53.34))
d3,g3,s3=C_.pinpos("Q3","5"),C_.pinpos("Q3","4"),C_.pinpos("Q3","1")
d4,g4,s4=C_.pinpos("Q4","5"),C_.pinpos("Q4","4"),C_.pinpos("Q4","1")
e=(d3[0],r2(d3[1]-2.54)); C_.wire(d3,e,"V_HV"); C_.power(G["RAILS"]["V_HV"],"V_HV",e)
for g,nn in ((g3,"Q3_G"),(g4,"Q4_G")):
    e=(r2(g[0]-2.54),g[1]); C_.wire(g,e,nn); C_.label(e,nn,(-1,0))
sw=(s3[0],r2((s3[1]+d4[1])/2)); C_.path_([s3,sw,d4],"BB_SW1"); C_.junction(sw)
e=(s4[0],r2(s4[1]+2.54)); C_.wire(s4,e,GND); C_.power("power:GND","GND",e)
e2=(r2(e[0]-10.16),e[1]); C_.wire(e,e2,None); C_.flag(e2)
LX=r2(sw[0]+25.4)
C_.place("L1",LX,sw[1],90,txt=(LX-1.27,sw[1]-3.81,LX-1.27,sw[1]+3.81))
a,b=C_.pinpos("L1","1"),C_.pinpos("L1","2")
tp=(r2(a[0]-2.54),a[1]); C_.path_([sw,tp,a],"BB_SW1"); C_.junction(tp)
top=(tp[0],r2(tp[1]+5.08)); C_.wire(tp,top,"BB_SW1"); C_.label(top,"BB_SW1",(0,1))
e=(r2(b[0]+2.54),b[1]); C_.wire(b,e,"BB_SW2"); C_.label(e,"BB_SW2",(1,0))
BOXR=r2(LX+22.86)
C_.box(12.7,12.7,BOXR,101.6,"U10 TPS552882 buck-boost: external FB, 1.2V reference, no I2C",(170,70,120))
# output row
BUS=115.57
PX=[r2(38.1+i*13.97) for i in range(4)]
C_.bank(["C309","C310","C311","C312"],38.1,r2(BUS+7.62),pitch=13.97,bus=("PORT_RAW",BUS))
RX=r2(PX[-1]+20.32)
C_.place("R301",RX,BUS,90,txt=(RX-5.08,BUS-3.81,RX-5.08,BUS+3.81))
ra,rb=C_.pinpos("R301","1"),C_.pinpos("R301","2")
st=(25.4,BUS)
C_.path_([st]+[(x,BUS) for x in PX]+[ra],"PORT_RAW")
for x in PX: C_.junction((x,BUS))
C_.label(st,"PORT_RAW",(-1,0))
FP=15.24
FX=[r2(RX+15.24+i*FP) for i in range(9)]
C_.bank([f"C{i}" for i in range(313,321)]+["C321"],FX[0],r2(BUS+7.62),pitch=FP,bus=("5V_PORT",BUS))
XR=r2(FX[-1]+27.94)
TAP5=r2(RX+7.62)
C_.path_([rb,(TAP5,BUS)]+[(x,BUS) for x in FX]+[(XR,BUS)],"5V_PORT")
for x in [TAP5]+FX: C_.junction((x,BUS))
e=(TAP5,r2(BUS-5.08)); C_.wire((TAP5,BUS),e,"5V_PORT"); C_.power(G["RAILS"]["5V_PORT"],"5V_PORT",e)
e=(FX[1],r2(BUS-5.08)); C_.wire((FX[1],BUS),e,"5V_PORT"); C_.flag(e)
C_.bank([("R302","R303")],XR,r2(BUS+7.62),bus=("5V_PORT",BUS))
C_.box(12.7,102.87,r2(XR+15.24),r2(BUS+33.02),"Output: R301 shunt, then 8 x 330 uF FRS array. FB is taken from the capacitor side",(170,70,120))
C_.text("5.145 V nominal: 1.2 V x (1 + 120k / 36.5k). TPS552882 limits at 50 mV across R301 = 5 A.",r2(RX-7.62),r2(BUS+30.48),1.27,False)
# --- Box B: MP4572
Y=196.85
UB=127.0
C_.place("U11",UB,Y,0,txt=(r2(UB-5.08),r2(Y-7.62),r2(UB-5.08),r2(Y-5.08)))
C_.auto("U11",skip=("8","6","5","4","12","3","1","2"))
ytop=C_.top_caps("U11",["8"],"MP_IN",["C330","C331"],flag=True)
# OR-ing diodes feed IN directly
pin_=C_.pinpos("U11","8"); DK=r2(pin_[0]-5.08)
for ref,src,yy in (("D302","V_HV",ytop),("D303","5V_PORT",r2(ytop-7.62))):
    dx=r2(DK-5.08)
    C_.place(ref,dx,yy,180,txt=(r2(dx+1.27),r2(yy-1.91),r2(dx+1.27),r2(yy+2.54)))
    k_=C_.pinpos(ref,"1"); a_=C_.pinpos(ref,"2")
    assert NETPIN_(ref,"1")=="MP_IN"
    if k_[0]<a_[0]: sys.exit("D302 orientation")
    C_.wire(k_,(DK,yy),"MP_IN")
    e=(r2(a_[0]-2.54),yy); C_.wire(a_,e,src); C_.power(G["RAILS"][src],src,e)
C_.wire((DK,r2(ytop-7.62)),(DK,ytop),"MP_IN"); C_.wire((DK,ytop),(pin_[0],ytop),"MP_IN"); C_.junction((DK,ytop))
C_.hang("U11","6","MP_VCC","C333",dist=12.7)
C_.branch("U11","5",[(25.4,[],["R320"])])
# FB: series resistor down to the divider node
fb=C_.pinpos("U11","4"); fx=r2(fb[0]-38.1); C_.wire(fb,(fx,fb[1]),"MP_FB"); C_.label((r2(fb[0]-2.54),fb[1]),"MP_FB",(-1,0))
C_.place("R323",fx,r2(fb[1]+2.54),180); t_,b_=C_.vpins("R323"); assert NETPIN_("R323",t_)=="MP_FB"
nd=C_.pinpos("R323",b_); dx=r2(fx-17.78); C_.wire(nd,(dx,nd[1]),"MP_FBT")
C_.chain(dx,nd[1],"MP_FBT",["R321"],up=True); C_.chain(dx,nd[1],"MP_FBT",["R322"]); C_.junction((dx,nd[1])); C_.label((r2(nd[0]-2.54),nd[1]),"MP_FBT",(-1,0))
C_.branch("U11","12",[(68.58,["R324"],["R325"]),(81.28,[],[("D301",270)])])
C_.branch("U11","3",[(15.24,[("R326",0,1.27)],[])])
C_.bridge("U11","1","2","C332",15.24,labels=False)
b1=C_.pinpos("U11","1"); e=(r2(b1[0]+15.24),r2(b1[1]-2.54)); C_.wire((r2(b1[0]+15.24),b1[1]),e,"MP_BST"); C_.junction((r2(b1[0]+15.24),b1[1])); C_.label(e,"MP_BST",(0,-1))
sw=C_.pinpos("U11","2"); lx=r2(sw[0]+27.94)
C_.place("L2",lx,sw[1],90,txt=(r2(lx-2.54),r2(sw[1]-3.81),r2(lx-2.54),r2(sw[1]+3.81)))
la,lb=C_.pinpos("L2","1"),C_.pinpos("L2","2")
C_.wire(sw,la,"MP_SW"); C_.junction((r2(sw[0]+15.24),sw[1])); C_.label((r2(sw[0]+17.78),sw[1]),"MP_SW",(1,0))
ox=r2(lb[0]+7.62); o2=r2(ox+13.97)
C_.path_([lb,(ox,lb[1]),(o2,lb[1])],"3V3"); C_.junction((ox,lb[1]))
C_.place("C334",ox,r2(lb[1]+2.54),0); C_.place("C335",o2,r2(lb[1]+2.54),0)
for r_ in ("C334","C335"): C_.power("power:GND","GND",C_.pinpos(r_,"2"))
e=(ox,r2(lb[1]-5.08)); C_.wire((ox,lb[1]),e,"3V3"); C_.power(G["RAILS"]["3V3"],"3V3",e)
e=(o2,r2(lb[1]-5.08)); C_.wire((o2,lb[1]),e,"3V3"); C_.flag(e)
C_.box(12.7,r2(Y-43.18),r2(o2+15.24),r2(Y+36.83),"U11 MP4572: 3.3V, D302 and D303 OR-ed into IN",(200,110,0))
# --- Box C: core bucks
def core(u,x,y,items,title,col,fl):
    C_.place(u,x,y,0,txt=(r2(x+3.81),r2(y+7.62),r2(x+3.81),r2(y+10.16)))
    C_.auto(u,skip=("4",))
    C_.top_caps(u,["4"],"3V3",[items[0]],rise=10.16)
    C_.bank(items[1:],r2(x+27.94),r2(y-5.08),pitch=13.97)
    flag_on(fl)
    C_.box(r2(x-22.86),r2(y-26.67),r2(x+27.94+13.97*(len(items)-1)-2.54),r2(y+19.05),title,col)
XB=r2(o2+15.24+25.4)
core("U12",XB,r2(Y-12.7),["C341","L3",None,("R330","R331"),"C340","C342"],"U12 TMI3113: 1.15V hub core (1.147V)",(0,130,90),"C342")
core("U38",XB,r2(Y+35.56),["C344","L4",None,("R332","R333"),"C343","C345",None,("R334","C347")],"U38 TMI3113: 1.2V bridge, delayed after 3.3V",(0,130,90),"C345")
# --- Box D: INA180
IX=r2(BOXR+58.42); IY=48.26
C_.place("U36",IX,IY,0,txt=(IX+7.62,IY-6.35,IX+7.62,IY+6.35))
C_.auto("U36",skip=("5","3","4"))
C_.top_caps("U36",["5"],"3V3",["C351"],rise=10.16)
# Shunt sense: series resistors straight into + and -, C350 across them
pp,pn=C_.pinpos("U36","3"),C_.pinpos("U36","4"); cx=r2(min(pp[0],pn[0])-15.24); assert r2(pn[1]-pp[1])==5.08,(pp,pn)
C_.place("C350",cx,r2(pp[1]+2.54),0,txt=(r2(cx+1.5),r2(pp[1]+1.9),r2(cx+1.5),r2(pp[1]+4.2)))
t_,b_=C_.vpins("C350"); assert NETPIN_("C350",t_)=="INA_P" and NETPIN_("C350",b_)=="INA_N"
C_.wire(pp,(cx,pp[1]),"INA_P"); C_.wire(pn,(cx,pn[1]),"INA_N")
rx=r2(cx-10.16)
C_.place("R340",rx,pp[1],90,txt=(r2(rx-1.27),r2(pp[1]-3.2),r2(rx+4.45),r2(pp[1]-3.2)))
C_.place("R341",rx,pn[1],90,txt=(r2(rx-1.27),r2(pn[1]+3.2),r2(rx+4.45),r2(pn[1]+3.2)))
for r_,n1,n2,yy in (("R340","PORT_RAW","INA_P",pp[1]),("R341","5V_PORT","INA_N",pn[1])):
    a1,a2=C_.pinpos(r_,"1"),C_.pinpos(r_,"2"); assert NETPIN_(r_,"1")==n1 and a1[0]<a2[0]
    C_.wire(a2,(cx,yy),n2)
e=(r2(C_.pinpos("R340","1")[0]-2.54),pp[1]); C_.wire(C_.pinpos("R340","1"),e,"PORT_RAW"); C_.label(e,"PORT_RAW",(-1,0))
e=(r2(C_.pinpos("R341","1")[0]-2.54),pn[1]); C_.wire(C_.pinpos("R341","1"),e,"5V_PORT"); C_.power(G["RAILS"]["5V_PORT"],"5V_PORT",e)
C_.label((cx,pp[1]),"INA_P",(0,-1)); C_.label((cx,pn[1]),"INA_N",(0,1))
C_.junction((cx,pp[1])); C_.junction((cx,pn[1]))
C_.box(r2(BOXR+2.54),12.7,r2(BOXR+91.44),101.6,"U36 INA180A1: 200 mV/A, across R301",(0,120,170))

# ================== Root ==================
R=Sheet("root","A3","USB-C hub: sheets 1-3 of 10 drawn")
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
PEND=["VBUS_HOST","HOST_CC1","HOST_CC2","DP_HPD","MUX_FLIP","MUX_CTL0","MUX_CTL1","PORT_CURRENT_SENSE"]
SX,SY=45.72,50.8
sheetblk(S1,SX,SY,63.5,35.56,2,[],SHARED)
sheetblk(S2,177.8,SY,63.5,55.88,3,SHARED,PEND)
sheetblk(S3,45.72,127.0,63.5,20.32,4,[],["PORT_CURRENT_SENSE","PORT_RAIL_PG"])
for i,n in enumerate(SHARED):
    y=r2(SY+5.08+i*5.08); R.wire((r2(SX+63.5),y),(177.8,y),n)
for i,n in enumerate(PEND):
    y=r2(SY+5.08+i*5.08); p=(r2(241.3+7.62),y); R.wire((241.3,y),p,n); R.label(p,n,(1,0))
for i,n in enumerate(["PORT_CURRENT_SENSE","PORT_RAIL_PG"]):
    y=r2(127.0+5.08+i*5.08); p=(r2(109.22+7.62),y); R.wire((109.22,y),p,n); R.label(p,n,(1,0))
R.text("Sheets 4-10 are not drawn yet. Unconnected labels go to sheets 4, 5, 8 and 9.",45.72,167.64,1.5,False)
open(os.path.join(OUT,"power_rails.kicad_sch"),"w").write(C_.write(uuid_=str(uuid.uuid5(G["NS"],"file3"))))
open(os.path.join(OUT,"usb-c-hub.kicad_sch"),"w").write(R.write(extra='  (sheet_instances (path "/" (page "1")))\n',uuid_=ROOT_UUID))
# expected nets for the verifier
import json
NL=G["NL"]
exp=collections.defaultdict(set)
for name,nd in NL["nets"].items():
    exp[name]|={f"{r_}.{p}" for r_,p,_,_ in nd}
for x in comps3:
    for p,(n,net) in x["pins"].items():
        if net==NC: continue
        name=net if net in GLOBALS else ("/"+net if net in HIER3 else f"/{S3}/{net}")
        exp[name].add(f'{x["ref"]}.{p}')
ncs=[f'{c["ref"]}.{p}' for c,p,_ in NL["ncs"]]+[f'{x["ref"]}.{p}' for x in comps3 for p,(n,net) in x["pins"].items() if net==NC]
json.dump(dict(nets={k:sorted(v) for k,v in exp.items()},nc=ncs,refs=sorted(comps)),open(os.path.join(OUT,"expected.json"),"w"),indent=0)
print("sheet 3 written;",len(comps3),"parts;",len(C_.items),"items")
