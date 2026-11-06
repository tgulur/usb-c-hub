#!/usr/bin/env python3
"""Sheet 5 library: lib/usb-c-hub-video.kicad_sym. Pins from the Lontium LT8711UXC_U3 datasheet R0.1, table 6.2.1."""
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
I,O,D,A="input","output","bidirectional","passive"
w=38.1;h=38.1
L=[("B10_R1N_D0P","13",I),("B11_R1P_D0N","14",I),("A2_T1P_D1P","16",I),("A3_T1N_D1N","17",I),None,("A10_R2N_D2P","19",I),("A11_R2P_D2N","20",I),("B2_T2P_D3P","22",I),("B3_T2N_D3N","23",I),None,
   ("AUXP","29",D),("AUXN","28",D),None,("DCAUXP_GPIO15","30",D),("DCAUXN_GPIO14","27",D),None,("UCC1_DRX_HPD","36",D),("UCC2_GPIO18","35",D),None,("RST_N","37",I),None,("GPIO12","25",D),None,("XTALI","31",I),("XTALO","32",O)]
R=[("HTX_CP","2",O),("HTX_CN","1",O),("HTX_D0P","5",O),("HTX_D0N","4",O),("HTX_D1P","8",O),("HTX_D1N","7",O),("HTX_D2P","11",O),("HTX_D2N","10",O),None,("HTX_HPD","44",I),("HTX_DSDA","45",D),("HTX_DSCL","46",D),("HTX_CEC","24",D),None,
   ("CSDA_S","39",D),("CSCL_S","40",I),None,("INT_GPIO20","38",D),("I2C_ADDR","42",D),("MODE_SEL","43",D),None,("DP","47",D),("DM","48",D),None,("REXT","26",A)]
p=column(L,-w-2.54,30.48,0)+column(R,w+2.54,30.48,180)
for n,num,x in (("VCC12_TX","[3,9]",-22.86),("VCC12_RX","[15,21]",-17.78),("VDD12","[12,34]",-12.7),("VCC33_TX","6",7.62),("VCC33_RX","18",10.16),("VCC33_IO","[33,41]",12.7)):
    p+=pin("power_in",n,num,x,h+2.54,270)
p+=pin("power_in","EPAD","49",0,-h-2.54,90)
syms=[symbol("LT8711UXC","U","LT8711UXC","Package_DFN_QFN:QFN-48-1EP_6x6mm_P0.4mm_EP4.6x4.6mm","https://file1.elecfans.com/web3/M00/42/BB/wKgZO2lD1kWAb1YPACXXkWAEoTA806.pdf",
 "DP 1.4 to HDMI 2.0 bridge, QFN-48 6x6; exposed pad is ground","LT8711UXC_U3Q10CEM","Lontium",rect(-w,h,w,-h),p,(-7.62,2.54),(-7.62,0),"displayport hdmi bridge")]
# 4-pad crystal with both case pads at the bottom, so its ground can point down
b=rect(-1.016,1.778,1.016,-1.778,"none")+g["poly"]([(-1.778,1.27),(-1.778,-1.27)])+g["poly"]([(1.778,1.27),(1.778,-1.27)])
p=pin("passive","1","1",-5.08,0,0,ln=3.302)+pin("passive","3","3",5.08,0,180,ln=3.302)+pin("passive","GND","[2,4]",0,-5.08,90,ln=3.302,stack=True)
s=symbol("Crystal_4P","Y","Crystal","Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm","","Crystal with pads 1 and 3 active, pads 2 and 4 to ground","","",b,p,(-2.54,3.81),(2.54,3.81),"crystal")
syms.append(s.replace("(pin_names (offset 1.016))","(pin_numbers (hide yes))\n    (pin_names (offset 0) (hide yes))"))
open(os.path.join(LIB,"usb-c-hub-video.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib_video")\n  (generator_version "10.0")\n'+"".join(syms)+")\n")
print("video library written")
