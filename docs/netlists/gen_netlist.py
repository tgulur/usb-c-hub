#!/usr/bin/env python3
"""Source of truth for the Sheet 1 and Sheet 2 connection tables.
Writes sheet1_power_input.csv, sheet2_pd_controller.csv and tables.md, and fails on
unconnected pins, missing pins, single-node nets or out-of-window strap dividers."""
import csv, collections, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
GND = "GND"; NC = "NC"
comps = []   # sheet, ref, value, mpn, fab, {pin:(name,net)}

def add(sheet, ref, value, mpn, fab, pins):
    comps.append(dict(sheet=sheet, ref=ref, value=value, mpn=mpn, fab=fab, pins=pins))
def two(sheet, ref, value, mpn, fab, a, b):
    add(sheet, ref, value, mpn, fab, {"1": ("1", a), "2": ("2", b)})

CAP10N = ("10 nF 50V X7R 0402", "CL05B103KB5NNNC", "C15195")
CAP100N = ("100 nF 50V X7R 0402", "CL05B104KB54PNC", "C307331")
CAP220N = ("220 nF 16V X7R 0402", "CL05B224KO5NNNC", "C16772")
CAP220P = ("220 pF 50V C0G 0402", "GRM1555C1H221JA01D", "C71693")
CAP1U = ("1 uF 25V X5R 0402", "CL05A105KA5NQNC", "C52923")
CAP4U7 = ("4.7 uF 25V X5R 0603", "CL10A475KA8NQNC", "C69335")
CAP10U = ("10 uF 10V X5R 0603", "CL10A106KP8NNNC", "C19702")
CAP22U = ("22 uF 25V X5R 0805", "CL21A226MAQNNNE", "C45783")
CAP47U = ("47 uF 35V tantalum", "T491X476K035AT", "C87110")
R10K = ("10 kOhm 1% 0402", "0402WGF1002TCE", "C25744")
R100K = ("100 kOhm 1% 0402", "0402WGF1003TCE", "C25741")
R1M = ("1 MOhm 1% 0402", "0402WGF1004TCE", "C26083")
R47K = ("47 kOhm 1% 0402", "0402WGF4702TCE", "C25792")
R100 = ("100 Ohm 1% 0402", "0402WGF1000TCE", "C25076")
CAP1U50 = ("1 uF 50V X7R 0603", "CL10B105KB8NQNC", "C5199872")
CAP1N = ("1 nF 50V X7R 0402", "0402B102K500NT", "C1523")
RSNUB = ("3.48 Ohm 1% 0603", "RI0603L3R48FT", "C55585860")
TVS = ("22V TVS, TVS2200 type", "TVS2200DRVR(ES)", "C49383415")
def tvs(sheet, ref, net):
    add(sheet, ref, *TVS, {**{p: ("GND", GND) for p in "123"}, **{p: ("IN", net) for p in "456"}, "7": ("PAD", GND)})

# ---------------- Sheet 1: power_input ----------------
S1 = "power_input"
j8 = {}
names = {"A1":("GND",GND),"A12":("GND",GND),"B1":("GND",GND),"B12":("GND",GND),
         "A4":("VBUS","VBUS_CHG"),"A9":("VBUS","VBUS_CHG"),"B4":("VBUS","VBUS_CHG"),"B9":("VBUS","VBUS_CHG"),
         "A5":("CC1","CHG_CC1"),"B5":("CC2","CHG_CC2"),"S":("SHELL",GND)}
for p,n in {"A2":"TX1+","A3":"TX1-","A6":"D+","A7":"D-","A8":"SBU1","A10":"RX2-","A11":"RX2+",
            "B2":"TX2+","B3":"TX2-","B6":"D+","B7":"D-","B8":"SBU2","B10":"RX1-","B11":"RX1+"}.items():
    names[p]=(n,NC)
add(S1,"J8","USB-C receptacle, charger input","1054500101","C134092",names)
for i,r in enumerate(["C101","C102","C103","C104"]): two(S1,r,*CAP10N,"VBUS_CHG",GND)
two(S1,"C105",*CAP1U,"VBUS_CHG",GND)
two(S1,"C106",*CAP4U7,"VBUS_CHG","SNUB_CHG")
two(S1,"R101",*RSNUB,"SNUB_CHG",GND)
tvs(S1,"D101","VBUS_CHG")
two(S1,"F1","7 A fuse 125V 2410","0451007.MRL","C99548","VBUS_CHG","VBUS_CHG_F")
two(S1,"R107",*R47K,"VBUS_CHG",GND)
add(S1,"U35","Ideal diode controller, dual gate","LM74720QDRRRQ1","C5219205",{
    "1":("GATE","Q1_GATE"),"2":("A","VBUS_CHG_F"),"3":("VSNS","VBUS_CHG_F"),"4":("SW","LM_SW"),"5":("OV","LM_OV"),
    "6":("EN","SINK_EN"),"7":("GND",GND),"8":("PD","Q2_GATE"),"9":("LX","LM_LX"),"10":("CAP","LM_CAP"),
    "11":("VS","LM_DRAIN"),"12":("C","LM_DRAIN"),"13":("RTN pad",NC)})
two(S1,"C107",*CAP100N,"VBUS_CHG_F",GND)
two(S1,"L101","100 uH 340 mA, Isat 270 mA, 1210","CBC3225T101MR","C90316","LM_LX","LM_DRAIN")
two(S1,"C108",*CAP1U50,"LM_DRAIN",GND)
two(S1,"C113",*CAP1U50,"LM_CAP","LM_DRAIN")
two(S1,"R102","91 kOhm 1% 0402","0402WGF9102TCE","C4147","LM_SW","CHG_MON")
two(S1,"R106","8.2 kOhm 1% 0402","0402WGF8201TCE","C25924","CHG_MON","LM_OV")
two(S1,"R103","5.6 kOhm 1% 0402","0402WGF5601TCE","C25908","LM_OV",GND)
two(S1,"R104",*R100K,"SINK_EN",GND)
two(S1,"R105",*R100,"Q2_GATE","Q2_DVDT")
two(S1,"C109",*CAP10N,"Q2_DVDT",GND)
add(S1,"D103","18V zener, Q2 gate clamp","BZT52C18","C19077414",{"K":("K","Q2_GATE"),"A":("A","V_HV")})
add(S1,"Q1","40V 1 mOhm N-MOSFET, ideal diode","BSC010N04LS6ATMA1","C7220836",
    {**{p:("S","VBUS_CHG_F") for p in "123"},"4":("G","Q1_GATE"),**{p:("D","LM_DRAIN") for p in "5678"}})
add(S1,"Q2","40V 1 mOhm N-MOSFET, load disconnect","BSC010N04LS6ATMA1","C7220836",
    {**{p:("S","V_HV") for p in "123"},"4":("G","Q2_GATE"),**{p:("D","LM_DRAIN") for p in "5678"}})
two(S1,"C110",*CAP47U,"V_HV",GND)
two(S1,"C111",*CAP22U,"V_HV",GND)
two(S1,"C112",*CAP100N,"V_HV",GND)

# ---------------- Sheet 2: pd_controller ----------------
S2 = "pd_controller"
PINNAMES = {1:"PP_HV2",2:"PP_HV2",3:"VBUS2",4:"VBUS2",5:"VIN_3V3",6:"ADCIN1",7:"DRAIN2",8:"DRAIN1",9:"LDO_3V3",10:"ADCIN2",
 11:"PP_HV1",12:"PP_HV1",13:"VBUS1",14:"VBUS1",15:"DRAIN1",16:"GPIO0",17:"GPIO1",18:"GPIO2",19:"DRAIN1",20:"GND",
 21:"I2C3_SCL/GPIO5",22:"I2C3_SDA/GPIO6",23:"I2C3_IRQ/GPIO7",24:"C_CC1",25:"PP_CABLE",26:"C_CC2",27:"I2C1_SCL",28:"I2C1_SDA",
 29:"I2C1_IRQ",30:"GPIO3/HPD",31:"GPIO4",32:"I2C2_SCL",33:"I2C2_SDA",34:"I2C2_IRQ",35:"LDO_1V8",36:"SPI_POCI",37:"SPI_PICO",
 38:"SPI_CLK",39:"SPI_CS",40:"GPIO12",41:"GPIO13",42:"GPIO14",43:"GPIO15",44:"HRESET",45:"GND",46:"GND",47:"GND",
 48:"GPIO16/PP_EXT1",49:"GPIO17/PP_EXT2",50:"C_USB_P/GPIO18",51:"GND",52:"DRAIN2",53:"C_USB_N/GPIO19",54:"GPIO20",55:"GPIO21",
 56:"DRAIN2",57:"DRAIN2",58:"DRAIN1",59:"PPAD"}
def pdc(ref, x, nets):
    common = {5:"3V3",6:f"{x}_ADCIN1",9:f"{x}_LDO3V3",10:f"{x}_ADCIN2",25:"5V_PORT",35:f"{x}_LDO1V8",
      36:f"{x}_SPI_POCI",37:f"{x}_SPI_PICO",38:f"{x}_SPI_CLK",39:f"{x}_SPI_CS",44:GND,59:GND,
      20:GND,45:GND,46:GND,47:GND,51:GND,27:"I2C_SYS_SCL",28:"I2C_SYS_SDA",29:f"{x}_IRQ",
      17:f"{x}_GPIO1"}
    for p in (8,15,19,58): common[p]=f"{x}_DRAIN1"
    for p in (7,52,56,57): common[p]=f"{x}_DRAIN2"
    common.update(nets)
    pins={}
    for n,name in PINNAMES.items(): pins[str(n)]=(name,common.get(n,NC))
    add(S2,ref,"USB-C PD controller, "+("laptop port J1" if x=="H" else "charger port J8"),"TPS65987DDHRSHR","C2868843",pins)
pdc("U2","H",{3:"VBUS_HOST",4:"VBUS_HOST",13:"VBUS_HOST",14:"VBUS_HOST",1:"V_HV",2:"V_HV",11:"V_HV",12:"V_HV",
   24:"HOST_CC1",26:"HOST_CC2",30:"DP_HPD",40:"MUX_FLIP",41:"MUX_CTL0",42:"MUX_CTL1",
   31:"FRS_TRIG",32:"H_I2C2_SCL",33:"H_I2C2_SDA"})
pdc("U34","C",{3:"VBUS_CHG",4:"VBUS_CHG",13:"VBUS_CHG",14:"VBUS_CHG",1:GND,2:GND,11:GND,12:GND,
   24:"CHG_CC1",26:"CHG_CC2",48:"SINK_EN",32:"C_I2C2_SCL",33:"C_I2C2_SDA"})
# laptop-port VBUS filter, placed at J1 (J1 itself is on sheet 4)
for r in ("C201","C202","C203","C204"): two(S2,r,*CAP10N,"VBUS_HOST",GND)
two(S2,"C205",*CAP1U,"VBUS_HOST",GND)
two(S2,"C206",*CAP4U7,"VBUS_HOST","SNUB_HOST")
two(S2,"R201",*RSNUB,"SNUB_HOST",GND)
tvs(S2,"D201","VBUS_HOST")
two(S2,"C207",*CAP4U7,"V_HV",GND)
STRAP = {76800:("0402WGF7682TCE","C26987"),24300:("0402WGF2432TCE","C26969"),100000:("0402WGF1003TCE","C25741"),10000:("0402WGF1002TCE","C25744"),
         56200:("0402WGF5622TCE","C54968"),44200:("FRC0402F4422TS","C2933098"),71500:("0402WGF7152TCE","C43534"),29400:("FRC0402F2942TS","C5203996")}
def support(x, n, r1a1, r2a1, r1a2, r2a2, cc1, cc2):
    b = n*10  # refs C211.. / C231..
    two(S2,f"C{200+b+1}",*CAP220P,cc1,GND)
    two(S2,f"C{200+b+2}",*CAP220P,cc2,GND)
    two(S2,f"C{200+b+3}",*CAP10U,"3V3",GND)
    two(S2,f"C{200+b+4}",*CAP10U,f"{x}_LDO3V3",GND)
    two(S2,f"C{200+b+5}",*CAP4U7,f"{x}_LDO1V8",GND)
    two(S2,f"C{200+b+6}",*CAP4U7,"5V_PORT",GND)
    two(S2,f"C{200+b+7}",*CAP100N,f"{x}_LDO3V3",GND)
    two(S2,f"R{200+b+1}",f"{r1a1/1000:g} kOhm 1% 0402",*STRAP[r1a1],f"{x}_LDO3V3",f"{x}_ADCIN1")
    two(S2,f"R{200+b+2}",f"{r2a1/1000:g} kOhm 1% 0402",*STRAP[r2a1],f"{x}_ADCIN1",GND)
    two(S2,f"R{200+b+3}",f"{r1a2/1000:g} kOhm 1% 0402",*STRAP[r1a2],f"{x}_LDO3V3",f"{x}_ADCIN2")
    two(S2,f"R{200+b+4}",f"{r2a2/1000:g} kOhm 1% 0402",*STRAP[r2a2],f"{x}_ADCIN2",GND)
    two(S2,f"R{200+b+5}",*R10K,f"{x}_LDO3V3",f"{x}_SPI_POCI")
    two(S2,f"R{200+b+6}",*R10K,f"{x}_LDO3V3",f"{x}_FL_WP")
    two(S2,f"R{200+b+7}",*R10K,f"{x}_LDO3V3",f"{x}_FL_HOLD")
    two(S2,f"R{200+b+8}",*R1M,f"{x}_GPIO1",GND)
    add(S2,"U42" if x=="H" else "U43","8 Mbit SPI flash, PD configuration","W25Q80DVSNIG","C401655",{
      "1":("/CS",f"{x}_SPI_CS"),"2":("DO",f"{x}_SPI_POCI"),"3":("/WP",f"{x}_FL_WP"),"4":("GND",GND),
      "5":("DI",f"{x}_SPI_PICO"),"6":("CLK",f"{x}_SPI_CLK"),"7":("/HOLD",f"{x}_FL_HOLD"),"8":("VCC",f"{x}_LDO3V3")})
support("H",1,76800,24300,100000,10000,"HOST_CC1","HOST_CC2")
support("C",3,56200,44200,71500,29400,"CHG_CC1","CHG_CC2")
DIV = {"U2 ADCIN1 BP_WaitFor3V3_Internal":(76800,24300,.20,.28),"U2 ADCIN2 I2C decode 000":(100000,10000,0,.18),
       "U34 ADCIN1 BP_WaitFor3V3_External":(56200,44200,.40,.48),"U34 ADCIN2 I2C decode 001":(71500,29400,.20,.38)}
two(S2,"R291",*R10K,"H_I2C2_SCL","H_LDO3V3")
two(S2,"R292",*R10K,"H_I2C2_SDA","H_LDO3V3")
two(S2,"R293",*R10K,"C_I2C2_SCL","C_LDO3V3")
two(S2,"R294",*R10K,"C_I2C2_SDA","C_LDO3V3")
two(S2,"R283",*R100K,"PORT_SHED_N","3V3")
two(S2,"R295",*R10K,"FRS_TRIG","3V3")
two(S2,"R296",*R10K,"I2C_SYS_SCL","3V3")
two(S2,"R297",*R10K,"I2C_SYS_SDA","3V3")
two(S2,"R298",*R10K,"H_IRQ","3V3")
two(S2,"R299",*R10K,"C_IRQ","3V3")
# housekeeping MCU
add(S2,"U39","Housekeeping MCU, 32 kB flash","STM32G030F6P6TR","C529330",{
    "1":("PB7/PB8","I2C_SYS_SDA"),"2":("PB9/PC14",NC),"3":("PC15",NC),"4":("VDD/VDDA","3V3"),"5":("VSS/VSSA",GND),
    "6":("NRST","MCU_NRST"),"7":("PA0","V_HV_MON"),"8":("PA1","CHG_MON"),"9":("PA2","PORT_CURRENT_SENSE"),"10":("PA3","PORT_RAIL_PG"),
    "11":("PA4","H_IRQ"),"12":("PA5","C_IRQ"),"13":("PA6","FRS_TRIG"),"14":("PA7","PORT_SHED_N"),"15":("PB0/PB1/PB2/PA8",NC),
    "16":("PA11[PA9]",NC),"17":("PA12[PA10]",NC),"18":("PA13","MCU_SWDIO"),"19":("PA14-BOOT0/PA15","MCU_SWCLK"),
    "20":("PB3/PB4/PB5/PB6","I2C_SYS_SCL")})
two(S2,"C281",*CAP100N,"3V3",GND)
two(S2,"C282",*CAP4U7,"3V3",GND)
two(S2,"C283",*CAP100N,"MCU_NRST",GND)
two(S2,"R281",*R100K,"V_HV","V_HV_MON")
two(S2,"R282",*R10K,"V_HV_MON",GND)
two(S2,"C284",*CAP1N,"V_HV_MON",GND)
two(S2,"C285",*CAP1N,"CHG_MON",GND)
add(S2,"J9","Debug and programming pads","pads","none",{"1":("3V3","3V3"),"2":("GND",GND),"3":("SWDIO","MCU_SWDIO"),
    "4":("SWCLK","MCU_SWCLK"),"5":("NRST","MCU_NRST"),"6":("SCL","I2C_SYS_SCL"),"7":("SDA","I2C_SYS_SDA")})

# ESD on the charger CC lines, at J8. Channels 3 and 4 unused.
add(S1,"U55","5.5V ESD array, charger CC","TPD4E05U06DQAR","C138714",{"1":("D1+","CHG_CC1"),"2":("D1-","CHG_CC2"),"3":("GND",GND),"4":("D2+",NC),"5":("D2-",NC),"6":("NC",NC),"7":("NC",NC),"8":("GND",GND),"9":("NC",NC),"10":("NC",NC)})

HIER = {S1:{"V_HV":"to sheets 2, 3","VBUS_CHG":"to sheet 2","CHG_MON":"to sheet 2 (MCU)","CHG_CC1":"to sheet 2","CHG_CC2":"to sheet 2","SINK_EN":"from sheet 2","GND":"global"},
        S2:{"V_HV":"from sheet 1","VBUS_CHG":"from sheet 1","CHG_MON":"from sheet 1","CHG_CC1":"from sheet 1","CHG_CC2":"from sheet 1","SINK_EN":"to sheet 1",
            "VBUS_HOST":"from sheet 4 (J1 A4, A9, B4, B9)","HOST_CC1":"from sheet 4 (J1 A5)","HOST_CC2":"from sheet 4 (J1 B5)",
            "3V3":"from sheet 3","5V_PORT":"from sheet 3","PORT_CURRENT_SENSE":"from sheet 3 (INA180 pin 1)","DP_HPD":"to sheet 5 (LT8711UXC pin 36)","PORT_RAIL_PG":"from sheet 3 (TPS552882 PG)","PORT_SHED_N":"to sheets 8, 9 (port switch gating)","I2C_SYS_SCL":"to sheet 5 (LT8711UXC pin 40)","I2C_SYS_SDA":"to sheet 5 (LT8711UXC pin 39)",
            "MUX_FLIP":"to sheet 4 (TUSB1064 pin 21)","MUX_CTL0":"to sheet 4 (TUSB1064 pin 22)","MUX_CTL1":"to sheet 4 (TUSB1064 pin 23)","GND":"global"}}

# ---------------- checks ----------------
err=[]
for c in comps:
    if c["ref"] in ("U2","U34"):
        miss=set(range(1,60))-{int(p) for p in c["pins"]}
        if miss: err.append(f'{c["ref"]} missing {miss}')
for rf,top in (("U39",20),("U35",13)):
    c=[x for x in comps if x["ref"]==rf][0]
    miss=set(range(1,top+1))-{int(p) for p in c["pins"]}
    if miss: err.append(f"{rf} missing {miss}")
refs=[c["ref"] for c in comps]
for r,k in collections.Counter(refs).items():
    if k>1: err.append("duplicate ref "+r)
for sheet in (S1,S2):
    nets=collections.defaultdict(list)
    for c in comps:
        if c["sheet"]!=sheet: continue
        for p,(n,net) in c["pins"].items():
            nets[net].append(f'{c["ref"]}.{p}')
    for net,nodes in nets.items():
        if net==NC: continue
        if len(nodes)<2 and net not in HIER[sheet]: err.append(f"{sheet}: {net} has one node {nodes}")
    for h in HIER[sheet]:
        if h not in nets: err.append(f"{sheet}: label {h} unused")
rep=[]
for k,(a,b,lo,hi) in DIV.items():
    d=b/(a+b); rep.append((k,a,b,round(d,3),lo,hi))
    if not lo<d<hi: err.append(f"divider {k} {d:.3f}")
R1,R2,R3=91e3,8.2e3,5.6e3
ov=[(v, round(v*(R1+R2+R3)/R3,1)) for v in (1.13,1.231,1.33)]
mon=(R2+R3)/(R1+R2+R3)
if R1+R2+R3>=120e3: err.append("ladder not under TI 120k guidance")
if ov[-1][1]*mon>3.3: err.append("CHG_MON above 3.3V")
if err: print("\n".join(err)); sys.exit(1)

# ---------------- output ----------------
for sheet,fn in ((S1,"sheet1_power_input.csv"),(S2,"sheet2_pd_controller.csv")):
    with open(fn,"w",newline="") as f:
        w=csv.writer(f); w.writerow(["ref","pin","pin_name","net","value","mpn","fab_part"])
        for c in comps:
            if c["sheet"]!=sheet: continue
            for p,(n,net) in c["pins"].items(): w.writerow([c["ref"],p,n,net,c["value"],c["mpn"],c["fab"]])

# ---------------- KiCad netlist (export version E) ----------------
import uuid, re, glob
LIB="/Applications/KiCad/KiCad.app/Contents/SharedSupport"
MFR=[("CL05","Samsung Electro-Mechanics"),("CL10","Samsung Electro-Mechanics"),("CL21","Samsung Electro-Mechanics"),("0402WGF","Uni-Royal"),
 ("FRC0402","Fojan"),("RI0603","Guangdong Hottech"),("GRM","Murata"),("T491","KEMET"),("TVS2200","ElecSuper"),("0451","Littelfuse"),
 ("LM74720","Texas Instruments"),("TPS65987","Texas Instruments"),("CBC3225","Taiyo Yuden"),("BZT52","hongjiacheng"),("BSC010","Infineon"),
 ("1054500101","Molex"),("STM32","STMicroelectronics"),("W25Q","Winbond"),("0402B","FH"),("TPD","Texas Instruments")]
def mfr(m):
    for p,n in MFR:
        if m.startswith(p): return n
    return ""
def plan(c):
    """footprint, symbol lib:part, pin->pad mapper"""
    r,m,v=c["ref"],c["mpn"],c["value"]
    same=lambda p:p
    if r in ("U2","U34"): return "usb-c-hub:TI_RSH_VQFN-56_7x7mm_SplitPads","usb-c-hub:TPS65987DDH",same
    if r=="U35": return "usb-c-hub:TI_DRR_WSON-12_3x3mm_EP1.06x2.5mm","usb-c-hub:LM74720-Q1",same
    if r=="U39": return "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm","MCU_ST_STM32G0:STM32G030F6Px",same
    if r in ("U42","U43"): return "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","usb-c-hub:W25Q80DVSNIG",same
    if r=="U55": return "Package_SON:USON-10_2.5x1.0mm_P0.5mm","usb-c-hub-ports:TPD4E05U06",same
    if r=="J8": return "Connector_USB:USB_C_Receptacle_Molex_105450-0101","Connector:USB_C_Receptacle",lambda p:"SH" if p=="S" else p
    if r=="J9": return "Connector_PinHeader_1.27mm:PinHeader_1x07_P1.27mm_Vertical","Connector:Conn_01x07_Pin",same
    if r in ("Q1","Q2"): return "Package_TO_SOT_SMD:TDSON-8-1","usb-c-hub:BSC010N04LS6",lambda p:"5" if p in "5678" else p
    if r in ("D101","D201"): return "Package_DFN_QFN:DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm","usb-c-hub:TVS2200",same
    if r=="D103": return "Diode_SMD:D_SOD-123","Device:D_Zener",lambda p:{"K":"1","A":"2"}[p]
    if r=="F1": return "usb-c-hub:Fuse_2410_6125Metric","Device:Fuse",same
    if r=="L101": return "Inductor_SMD:L_1210_3225Metric","Device:L",same
    if "tantalum" in v: return "Capacitor_Tantalum_SMD:CP_EIA-7343-43_Kemet-X","Device:C_Polarized",same
    pkg=re.search(r"(0402|0603|0805)",v).group(1)
    size={"0402":"1005","0603":"1608","0805":"2012"}[pkg]
    if r[0]=="C": return f"Capacitor_SMD:C_{pkg}_{size}Metric","Device:C",same
    return f"Resistor_SMD:R_{pkg}_{size}Metric","Device:R",same
def pintype(c,name):
    n=name.upper()
    if c["ref"][0] not in "U": return "passive"
    if n in ("GND","VSS/VSSA","PPAD","VIN_3V3","PP_CABLE","VDD/VDDA","VCC","VS","A","C","VSNS"): return "power_in" if n not in("A","C","VSNS") else "input"
    if n.startswith(("PP_HV","VBUS")): return "power_in"
    if n.startswith("LDO"): return "power_out"
    if n.startswith("DRAIN") or n=="RTN PAD": return "passive"
    if n in ("GATE","PD","LX","CAP"): return "output"
    if n in ("EN","OV","SW","NRST","HRESET") or n.startswith("ADCIN"): return "input"
    return "bidirectional"
GLOBAL={"GND","3V3","5V_PORT","V_HV"}
def netname(sheet,net):
    if net in GLOBAL: return net
    if net in HIER[S1] or net in HIER[S2]: return "/"+net
    return f"/{sheet}/{net}"
q=lambda t:'"'+str(t).replace('\\','\\\\').replace('"','\\"')+'"'
nets=collections.defaultdict(list); ncs=[]; compx=[]; fails=[]
for c in comps:
    fp,sym,mp=plan(c); c["fp"],c["sym"]=fp,sym
    seen={}
    for p,(n,net) in c["pins"].items():
        pad=mp(p)
        if pad in seen:
            if seen[pad]!=net: fails.append(f'{c["ref"]} pad {pad} two nets')
            continue
        seen[pad]=net
        if net==NC: ncs.append((c,pad,n)); continue
        nets[netname(c["sheet"],net)].append((c["ref"],pad,n,pintype(c,n)))
    c["pads"]=seen
    # footprint check against the installed KiCad library
    if not fp.startswith("usb-c-hub:"):
        lib,name=fp.split(":")
        f=f"{LIB}/footprints/{lib}.pretty/{name}.kicad_mod"
        if not os.path.exists(f): fails.append(f"missing footprint {fp}"); continue
        have=set(re.findall(r'\(pad "([^"]*)"',open(f).read()))-{""}
        extra=set(seen)-have; lack=have-set(seen)
        if extra: fails.append(f'{c["ref"]} {fp}: netlist pads not in footprint {sorted(extra)}')
        if lack: fails.append(f'{c["ref"]} {fp}: footprint pads with no net {sorted(lack)}')
    if not sym.startswith("usb-c-hub"):
        lib,name=sym.split(":")
        t=open(f"{LIB}/symbols/{lib}.kicad_sym").read()
        if f'(symbol "{name}"' not in t: fails.append(f"missing symbol {sym}")
# STM32 pin names against the KiCad symbol
t=open(f"{LIB}/symbols/MCU_ST_STM32G0.kicad_sym").read()
i=t.index('(symbol "STM32G030F6Px"'); j=t.index('(symbol "STM32G0',i+10); b=t[i:j]
symp=dict((num,nm) for nm,num in re.findall(r'\(name "([^"]+)"[^\n]*\n[^\n]*\n[^\n]*\n\s*\(number "([^"]+)"',b))
for p,(n,net) in [x for x in comps if x["ref"]=="U39"][0]["pins"].items():
    if p in symp and not any(k in symp[p] for k in re.split(r"[/\[\]-]",n) if k): fails.append(f"U39 pin {p}: {n} vs symbol {symp[p]}")
if fails: print("\n".join(fails)); sys.exit(1)
TS=uuid.UUID("7f0a3e52-1c5e-4b6a-9a11-2d3c4b5a6f70")
o=['(export','\t(version "E")','\t(design',f'\t\t(source {q("usb-c-hub.kicad_sch")})','\t\t(tool "gen_netlist.py, KiCad netlist format E")']
for i,(nm) in enumerate(("/",f"/{S1}/",f"/{S2}/"),1):
    o+= [f'\t\t(sheet (number {q(i)}) (name {q(nm)}) (tstamps {q("/" if i==1 else "/"+str(uuid.uuid5(TS,nm))+"/")}))']
o+=['\t)','\t(components']
for c in comps:
    nm=f'/{c["sheet"]}/'; st=uuid.uuid5(TS,nm); ts=uuid.uuid5(TS,c["ref"])
    o+=[f'\t\t(comp (ref {q(c["ref"])})',f'\t\t\t(value {q(c["value"])})',f'\t\t\t(footprint {q(c["fp"])})',
        f'\t\t\t(fields (field (name "MPN") {q(c["mpn"])}) (field (name "Manufacturer") {q(mfr(c["mpn"]))}) (field (name "LCSC") {q(c["fab"])}))',
        f'\t\t\t(libsource (lib {q(c["sym"].split(":")[0])}) (part {q(c["sym"].split(":")[1])}) (description {q(c["value"])}))',
        f'\t\t\t(sheetpath (names {q(nm)}) (tstamps {q("/"+str(st)+"/")}))',f'\t\t\t(tstamps {q(ts)}))']
o+=['\t)','\t(nets']
code=1
for name in sorted(nets,key=lambda n:(n!="GND",n)):
    o.append(f'\t\t(net (code {q(code)}) (name {q(name)})'); code+=1
    for r,p,n,ty in nets[name]:
        o.append(f'\t\t\t(node (ref {q(r)}) (pin {q(p)}) (pinfunction {q(n)}) (pintype {q(ty)}))')
    o.append('\t\t)')
for c,p,n in ncs:
    o+= [f'\t\t(net (code {q(code)}) (name {q("unconnected-("+c["ref"]+"-"+re.sub(r"[^A-Za-z0-9_+]","_",n)+"-Pad"+p+")")})',
         f'\t\t\t(node (ref {q(c["ref"])}) (pin {q(p)}) (pinfunction {q(n)}) (pintype "no_connect"))','\t\t)']; code+=1
o+=['\t)',')']
open("usb-c-hub_sheets1-2.net","w").write("\n".join(o)+"\n")
# round-trip check: parse the S-expression and compare with the source
def parse(txt):
    toks=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',txt); st=[[]]
    for k in toks:
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    assert len(st)==1; return st[0][0]
tree=parse(open("usb-c-hub_sheets1-2.net").read())
sec={x[0]:x for x in tree[1:]}
nc=len(sec["components"])-1; nn=[x for x in sec["nets"][1:]]; nodes=sum(len([y for y in n if y[0]=="node"]) for n in nn)
want=sum(len(c["pads"]) for c in comps)
if nc!=len(comps) or nodes!=want: print("round trip mismatch",nc,nodes,want); sys.exit(1)
print("KiCad netlist:",nc,"components",len(nn),"nets",nodes,"pads; custom:",sorted({c["fp"] for c in comps if c["fp"].startswith("usb-c-hub:")}),sorted({c["sym"] for c in comps if c["sym"].startswith("usb-c-hub:")}))

out=[]
def sect(sheet,title):
    out.append(f"## {title}\n\n### Off-sheet connections\n\n| Label | Direction |\n|---|---|")
    for k,v in HIER[sheet].items(): out.append(f"| {k} | {v} |")
    out.append("\n### Nets\n\n| Net | Connections |\n|---|---|")
    nets=collections.defaultdict(list)
    for c in comps:
        if c["sheet"]!=sheet: continue
        grp=collections.defaultdict(list)
        for p,(n,net) in c["pins"].items(): grp[net].append((p,n))
        for net,ps in grp.items():
            nets[net].append(f'{c["ref"]}.'+",".join(p for p,_ in ps))
    for net in sorted(nets,key=lambda n:(n in (GND,NC),n)):
        out.append(f"| {net} | {' '.join(nets[net])} |")
    out.append("\n### Parts\n\n| Ref | Part | MPN | Fab part | Footprint |\n|---|---|---|---|---|")
    for c in comps:
        if c["sheet"]==sheet: out.append(f'| {c["ref"]} | {c["value"]} | {c["mpn"]} | {c["fab"]} | {c["fp"]} |')
    out.append("")
sect(S1,"Sheet 1: power_input"); sect(S2,"Sheet 2: pd_controller")
out.append("## TPS65987DDH pin-by-pin\n\n| Pin | Name | U2 (laptop) | U34 (charger) |\n|---|---|---|---|")
u2=[c for c in comps if c["ref"]=="U2"][0]["pins"]; u34=[c for c in comps if c["ref"]=="U34"][0]["pins"]
for n in range(1,60): out.append(f'| {n} | {PINNAMES[n]} | {u2[str(n)][1]} | {u34[str(n)][1]} |')
open("tables.md","w").write("\n".join(out)+"\n")
print("OK",len(comps),"parts; pins",sum(len(c["pins"]) for c in comps))
for r in rep: print(r)
print("OV trip V (min,typ,max threshold):",ov,"CHG_MON ratio",round(mon,4),"at 20V",round(20*mon,2),"at max trip",round(ov[-1][1]*mon,2))
print("V_HV_MON at 24V",round(24*10/110,2),"inrush A",50e-6*120e-6/10e-9)
