#!/usr/bin/env python3
"""Sheet 3 library: lib/usb-c-hub-power.kicad_sym and lib/usb-c-hub-power.pretty. Leaves the frozen usb-c-hub library alone.
Land patterns: TI RPM0026A (TPS552882 SLVSFC5), MPS QFN-12 2.5x3 (MP4572 rev 1.0)."""
import os,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"gen_lib.py")).read()
g={"__file__":os.path.abspath(__file__)}
exec(src[:src.index("syms=[]")],g)
exec(src[src.index("# Project rail symbols"):src.index("for n in (\"V_HV\"")],g)
exec(src[src.index("# ---------- footprints ----------"):src.index("# LM74720-Q1, TI DRR0012F")],g)
pin,rect,symbol,rail,PAD,footprint,line,CU=[g[k] for k in "pin rect symbol rail PAD footprint line CU".split()]
LIB=g["LIB"]; PRETTY=os.path.join(LIB,"usb-c-hub-power.pretty"); os.makedirs(PRETTY,exist_ok=True)
def finish(s,pads,name,silk=""):
    open(os.path.join(PRETTY,name+".kicad_mod"),"w").write(s+silk+pads+")\n")
syms=[]
# --- TPS552882
w=17.78;h=22.86
b=rect(-w,h,w,-h);p=pin("power_in","VIN","3",-7.62,h+2.54,270)+pin("power_out","VCC","19",7.62,h+2.54,270)
y=17.78
for n,num,t in (("EN/UVLO","4","input"),("MODE","15","input"),("FSW","8","input"),("DITH/SYNC","7","input"),None,("ILIM","17","passive"),("COMP","18","passive"),("CDC","16","output")) if False else ():
    pass
for e in [("PG","5","open_collector"),("~{CC}","6","open_collector"),None,("EN/UVLO","4","input"),None,("CDC","16","output"),None,("MODE","15","input"),("FSW","8","input"),("DITH/SYNC","7","input"),("ILIM","17","passive"),("COMP","18","passive")]:
    if e: p+=pin(e[2],e[0],e[1],-w-2.54,y,0)
    y=round(y-2.54,2)
y=20.32-2.54
for e in [("DR1H","2","output"),("BOOT1","22","passive"),None,("SW1","23","passive"),("DR1L","1","output"),None,("BOOT2","20","passive"),None,("SW2","21","passive"),("SW2","25","passive"),None,("VOUT","11","power_out"),("VOUT","26","passive"),("ISP","12","input"),("ISN","13","input"),("FB","14","input")]:
    if e: p+=pin(e[2],e[0],e[1],w+2.54,y,180)
    y=round(y-2.54,2)
p+=pin("power_in","PGND","[9,24]",-5.08,-h-2.54,90)+pin("power_in","AGND","10",5.08,-h-2.54,90)
syms.append(symbol("TPS552882","U","TPS552882","usb-c-hub-power:TI_RPM_VQFN-HR-26_4x3.5mm","https://www.ti.com/lit/ds/symlink/tps552882.pdf",
 "36V 16A buck-boost converter, external feedback, 1.2V reference, no I2C needed; buck-side FETs are external","TPS552882RPMR","Texas Instruments",b,p,(-w,h+1.0),(0.0,h+1.0),"buck-boost"))
# --- MP4572
w=12.7;h=12.7
b=rect(-w,h,w,-h);p=pin("power_in","IN","8",0,h+2.54,270)
for n,num,y,t in (("PG","3",7.62,"open_collector"),("EN","12",2.54,"input"),("CCM/SYNCO","11",-2.54,"bidirectional"),("FB","4",-5.08,"input"),("FREQ","5",-7.62,"passive"),("VCC","6",-10.16,"power_out")):
    p+=pin(t,n,num,-w-2.54,y,0)
p+=pin("passive","BST","1",w+2.54,2.54,180)+pin("passive","SW","2",w+2.54,-2.54,180)+pin("power_in","GND","[7,9,10]",0,-h-2.54,90)
syms.append(symbol("MP4572","U","MP4572","usb-c-hub-power:MPS_QFN-12_2.5x3mm","https://www.monolithicpower.com/en/mp4572.html",
 "60V 2A synchronous buck, QFN-12; pins 9 and 10 are NC and tied to ground as MPS allows","MP4572GQB-Z","MPS",b,p,(-w,h+1.0),(2.54,h+1.0),"buck"))
# --- TMI3113
w=7.62;h=5.08
b=rect(-w,h,w,-h);p=pin("input","EN","1",-w-2.54,2.54,0)+pin("input","FB","6",-w-2.54,-2.54,0)
p+=pin("passive","LX","3",w+2.54,2.54,180)+pin("open_collector","PG","5",w+2.54,-2.54,180)
p+=pin("power_in","VIN","4",0,h+2.54,270)+pin("power_in","GND","2",0,-h-2.54,90)
syms.append(symbol("TMI3113","U","TMI3113","Package_TO_SOT_SMD:TSOT-23-6","https://pcbparts.dev/mcp/datasheet/C840538",
 "1 MHz 3A synchronous buck, 2.7-5.5V input, 0.6V reference, TSOT-23-6","TMI3113","TMI",b,p,(-w,h+1.0),(1.27,h+1.0),"buck"))
for n in ("1V15_CORE","1V2_VIDEO"): syms.append(rail(n))
open(os.path.join(LIB,"usb-c-hub-power.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib_power")\n  (generator_version "10.0")\n'+"".join(syms)+")\n")

def R(num,x0,y0,x1,y1,tag=""):
    return PAD(num,(x0+x1)/2,(y0+y1)/2,abs(x1-x0),abs(y1-y0),CU,rr=0.05,tag=tag)
# --- TPS552882, TI RPM0026A
name="TI_RPM_VQFN-HR-26_4x3.5mm"
p=""
TY=(-1.95,-1.275)
p+=R("1",-2.2,-1.6,-1.65,-1.375,"bar")+R("1",-1.825,*TY[:1],-1.425,TY[1])
p+=R("19",1.65,-1.6,2.2,-1.375,"bar")+R("19",1.425,TY[0],1.825,TY[1])
for n,x in (("23",-1.05),("22",-0.25),("21",0.25),("20",1.05)): p+=R(n,x-0.125,TY[0],x+0.125,TY[1])
for n,y,x1 in (("2",-1.0,-1.6),("3",-0.5,-1.475),("4",0,-1.475),("5",0.5,-1.475),("6",1.0,-1.6)):
    p+=R(n,-2.2,y-0.125,x1,y+0.125)
for n,y,x0 in (("18",-1.0,1.6),("17",-0.5,1.475),("16",0,1.475),("15",0.5,1.475),("14",1.0,1.6)):
    p+=R(n,x0,y-0.125,2.2,y+0.125)
BY=(1.325,1.95)
p+=R("7",-2.2,1.375,-1.7,1.6,"bar")+R("7",-1.85,BY[0],-1.5,BY[1])
p+=R("13",1.7,1.375,2.2,1.6,"bar")+R("13",1.5,BY[0],1.85,BY[1])
for n,x in (("8",-1.125),("9",-0.625),("10",-0.125),("11",0.625),("12",1.125)): p+=R(n,x-0.125,BY[0],x+0.125,BY[1])
for n,x in (("24",-0.625),("25",0),("26",0.625)): p+=R(n,x-0.1875,-0.7125,x+0.1875,0.7125)
s,_=footprint(name,"TI VQFN-HR-26 RPM0026A, 4 x 3.5 mm, HotRod with joined corner pads 1, 7, 13, 19","VQFN HotRod TPS552882",2.0,1.75,2.45,2.2,p)
sk=line(-2.11,-1.86,-1.9,-1.86,"F.SilkS",0.12)+line(1.9,-1.86,2.11,-1.86,"F.SilkS",0.12)+line(-2.11,1.86,-1.9,1.86,"F.SilkS",0.12)+line(1.9,1.86,2.11,1.86,"F.SilkS",0.12)
finish(s,p,name,sk)
# --- MP4572, MPS QFN-12
name="MPS_QFN-12_2.5x3mm"
p=PAD("1",-1.13,-0.375,0.9,0.25,CU,rr=0.2)+PAD("2",-1.03,0.375,1.1,0.25,CU,rr=0.2)
p+=PAD("8",1.03,-0.425,1.1,0.25,CU,rr=0.2)+PAD("7",1.03,0.425,1.1,0.25,CU,rr=0.2)
for n,x in (("12",-0.75),("11",-0.25),("10",0.25),("9",0.75)): p+=PAD(n,x,-1.45,0.25,0.7,CU,rr=0.2)
for n,x in (("3",-0.75),("4",-0.25),("5",0.25),("6",0.75)): p+=PAD(n,x,1.45,0.25,0.7,CU,rr=0.2)
s,_=footprint(name,"MPS QFN-12 2.5 x 3 mm, flip-chip with no exposed pad; pad 1 is shorter than pads 2, 7, 8 per MPS","QFN MP4572",1.25,1.5,1.85,2.05,p)
sk=line(-1.36,-1.61,-1.05,-1.61,"F.SilkS",0.12)+line(1.05,-1.61,1.36,-1.61,"F.SilkS",0.12)
finish(s,p,name,sk)
print("power library written")
