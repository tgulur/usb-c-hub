#!/usr/bin/env python3
"""Sheet 7 library: lib/usb-c-hub-hub.kicad_sym. Pins from Microchip DS00003850A, USB7206C 100-VQFN, Configuration 3 functions (table 3-5)."""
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
I,O,D,A,N="input","output","bidirectional","passive","no_connect"
L=[("USB2UP_DP","89",D),("USB2UP_DM","90",D),None,("USB3UP_TXDP","91",O),("USB3UP_TXDM","92",O),("USB3UP_RXDP","94",I),("USB3UP_RXDM","95",I),None,
   ("RESET_N","1",I),("PF30/VBUS_MON_UP","2",I),None,("CFG_STRAP1","21",I),("CFG_STRAP2","22",I),("CFG_STRAP3","23",I),("SPI_CE_N/CFG_NON_REM/PF20","69",D),("SPI_D0/CFG_BC_EN/PF22","70",D),None,
   ("SPI_CLK/PF21","68",D),("SPI_D1/PF23","71",D),("SPI_D2/PF24","72",D),("SPI_D3/PF25","73",D),None,
   ("PF3/I2S_SDI","44",D),("PF4/I2S_SDO","45",D),("PF5/I2S_SCK","46",D),("PF6/I2S_LRCK","47",D),("PF7/I2S_MCLK","48",D),("PF18/MSTR_I2C_CLK","61",D),("PF31/MSTR_I2C_DATA","3",D),("PF19/MIC_DET","66",D),("PF26/SLV_I2C_CLK","75",D),("PF27/SLV_I2C_DATA","76",D),None,
   ("TESTEN","24",I),("TEST1","63",A),("TEST2","64",A),("TEST3","65",A),("RBIAS","100",A),("ATEST","96",A),None,("XTALI/CLK_IN","98",I),("XTALO","97",O)]
R=[]
for k in (1,2,3,4,5):
    n={1:("5","6","7","8","10","11"),2:("14","15","16","17","19","20"),3:("27","28","29","30","32","33"),4:("34","35","36","37","39","40"),5:("81","82","83","84","86","87")}[k]
    R+=[(f"USB2DN_DP{k}/PRT_DIS_P{k}",n[0],D),(f"USB2DN_DM{k}/PRT_DIS_M{k}",n[1],D),(f"USB3DN_TXDP{k}",n[2],O),(f"USB3DN_TXDM{k}",n[3],O),(f"USB3DN_RXDP{k}",n[4],I),(f"USB3DN_RXDM{k}",n[5],I),None]
R+=[("PF17/PRT_CTL1","60",D),("PF16/PRT_CTL2","59",D),("PF15/PRT_CTL3","58",D),("PF14/PRT_CTL4","57",D),("PF13/PRT_CTL5","56",D),None,
    ("USB2DN_DP6/PRT_DIS_P6","42",A),("USB2DN_DM6/PRT_DIS_M6","41",A),("PF28/PRT_CTL6","77",D)]
NCP=[("PF8","49"),("PF9","50"),("PF10/PRT_CTL3_U3","51"),("PF11/PRT_CTL4_U3","52"),("PF12/PRT_CTL5_U3","54"),("PF29","74"),("NC","4"),("NC","12"),("NC","13"),("NC","80")]
R+=[None]+[(a,b,D if a!="NC" else N) for a,b in NCP]
rows=max(len(L),len(R)); h=round(((rows+1)//2+3)*2.54,2); w=33.02
top=round(((rows-1)//2)*2.54,2)
p=column(L,-w-2.54,top,0)+column(R,w+2.54,top,180)
p+=pin("power_in","VCORE","[9,18,25,31,38,55,78,85,93]",-27.94,h+2.54,270)+pin("power_in","VDD33","[26,43,53,62,67,79,88,99]",7.62,h+2.54,270)
p+=pin("power_in","VSS","101",0,-h-2.54,90)
s=symbol("USB7206C","U","USB7206C","Package_DFN_QFN:VQFN-100-1EP_12x12mm_P0.4mm_EP8x8mm","https://pcbparts.dev/mcp/datasheet/C3210686",
 "USB 3.2 Gen 2 hub, 5 x 10 Gbps + 1 x USB 2.0 downstream; PF pins named for strap Configuration 3","USB7206C-I/KDX","Microchip",rect(-w,h,w,-h),p,(-7.62,2.54),(-7.62,0),"usb hub")
open(os.path.join(LIB,"usb-c-hub-hub.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib_hub")\n  (generator_version "10.0")\n'+s+")\n")
print("hub library written",rows,"rows, h",h)
