#!/usr/bin/env python3
"""Sheet 4 library: lib/usb-c-hub-ports.kicad_sym. All footprints are KiCad stock parts. Leaves the other project libraries alone.
Pins from TI SLLSF48C (TUSB1064 RNQ), TI TPD4E02B04 and SLVSBO7O (TPD4E05U06 DQA)."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"gen_lib.py")).read()
g={"__file__":os.path.abspath(__file__)}
exec(src[:src.index("syms=[]")],g)
pin,rect,symbol,LIB=[g[k] for k in "pin rect symbol LIB".split()]
def column(rows,x,top,ang):
    o="";y=top
    for e in rows:
        if e: o+=pin(e[2],e[0],e[1],x,y,ang)
        y=round(y-2.54,2)
    return o
syms=[]
# --- TUSB1064, TI SLLSF48C
w=17.78;h=30.48
D="bidirectional";I="input";O="output"
L=[("TX1p","9",D),("TX1n","10",D),("RX1p","12",I),("RX1n","13",I),None,("RX2p","16",I),("RX2n","15",I),("TX2p","19",D),("TX2n","18",D),None,("SBU1","24",D),("SBU2","25",D),None,
   ("FLIP/SCL","21",I),("CTL0/SDA","22",I),("CTL1","23",I),None,("HPDIN","32",I),("I2C_EN","17",I),("NC","1","no_connect"),None,("EN","29",I)]
R=[("SSTXp","8",I),("SSTXn","7",I),("SSRXp","5",O),("SSRXn","4",O),None,("DP0p","40",O),("DP0n","39",O),("DP1p","37",O),("DP1n","36",O),("DP2p","34",O),("DP2n","33",O),("DP3p","31",O),("DP3n","30",O),None,
   ("AUXp","26",D),("AUXn","27",D),None,("EQ1","14",I),("EQ0","11",I),("SSEQ1","3",I),("SSEQ0/A0","38",I),("DPEQ1","2",I),("DPEQ0/A1","35",I)]
p=column(L,-w-2.54,25.4,0)+column(R,w+2.54,27.94,180)+pin("power_in","VCC","[6,20,28]",0,h+2.54,270)+pin("power_in","GND","41",0,-h-2.54,90)
syms.append(symbol("TUSB1064","U","TUSB1064","Package_DFN_QFN:Texas_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm","https://www.ti.com/lit/ds/symlink/tusb1064.pdf",
 "USB-C DP alt mode sink-side 10 Gbps redriver and mux, 8.1 Gbps DP; thermal pad is ground","TUSB1064IRNQT","Texas Instruments",rect(-w,h,w,-h),p,(-w,h+1.0),(2.54,h+1.0),"usb-c redriver displayport"))
# --- 4-channel USON-10 ESD arrays; 6, 7, 9, 10 are feed-through NC pads
def esd(name,names,mpn,ds,desc):
    w=10.16;h=7.62
    p=column([(names[0],"1",D),(names[1],"2",D),None,(names[2],"4",D),(names[3],"5",D)],-w-2.54,5.08,0)
    p+=column([("NC","10","no_connect"),("NC","9","no_connect"),None,("NC","7","no_connect"),("NC","6","no_connect")],w+2.54,5.08,180)
    p+=pin("power_in","GND","[3,8]",0,-h-2.54,90)
    return symbol(name,"U",name,"Package_SON:USON-10_2.5x1.0mm_P0.5mm",ds,desc,mpn,"Texas Instruments",rect(-w,h,w,-h),p,(-w,h+1.0),(0,h+1.0),"esd tvs usb")
syms.append(esd("TPD4E02B04",("IO1","IO2","IO3","IO4"),"TPD4E02B04DQAR","https://www.ti.com/lit/ds/symlink/tpd4e02b04.pdf","4-channel ESD array, 3.6V working voltage, 0.25 pF, for 10 Gbps lines"))
syms.append(esd("TPD4E05U06",("D1+","D1-","D2+","D2-"),"TPD4E05U06DQAR","https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf","4-channel ESD array, 5.5V working voltage, 0.5 pF, for CC, SBU and USB 2.0 lines"))
open(os.path.join(LIB,"usb-c-hub-ports.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib_ports")\n  (generator_version "10.0")\n'+"".join(syms)+")\n")
print("ports library written")
