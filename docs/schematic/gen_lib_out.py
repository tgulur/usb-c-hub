#!/usr/bin/env python3
"""Sheets 8-10 library: lib/usb-c-hub-out.kicad_sym and lib/usb-c-hub-out.pretty. Pins from TI SLLSES1E (HD3SS3220), TI TPS2553, Realtek RTL8153B-VB rev 1.3, Pulse J423.D. The two footprints use the fab's land data; check both against the makers' drawings at layout."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"gen_lib.py")).read()
g={"__file__":os.path.abspath(__file__)}
exec(src[:src.index("syms=[]")],g)
pin,rect,symbol,LIB=[g[k] for k in "pin rect symbol LIB".split()]
I,O,D,A,P,PO,N="input","output","bidirectional","passive","power_in","power_out","no_connect"
def column(rows,x,top,ang):
    o="";y=top
    for e in rows:
        if e: o+=pin(e[2],e[0],e[1],x,y,ang)
        y=round(y-2.54,2)
    return o
def box(name,ref,fp,ds,desc,mpn,mfr,L,R,T,B,w,kw="",h=None):
    rows=max(len(L),len(R)); hh=h or round(((rows+1)//2+1)*2.54,2); top=round(((rows-1)//2)*2.54,2)
    p=column(L,-w-2.54,top,0)+column(R,w+2.54,top,180)
    for n,num,x,t in T: p+=pin(t,n,num,x,hh+2.54,270)
    for n,num,x,t in B: p+=pin(t,n,num,x,-hh-2.54,90)
    return symbol(name,ref,name,fp,ds,desc,mpn,mfr,rect(-w,hh,w,-hh),p,(-w+1.27,-hh+3.81),(-w+1.27,-hh+1.27),kw)
syms=[]
syms.append(box("HD3SS3220","U","Package_DFN_QFN:Texas_RNH0030A_WQFN-30-1EP_2.5x4.5mm_P0.4mm_EP1.2x3.2mm","https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf","USB-C CC logic with VCONN and 10 Gbps 2:1 mux","HD3SS3220IRNHR","Texas Instruments",
 [("TXp","6",D),("TXn","7",D),("RXp","9",D),("RXn","10",D),None,("PORT","4",I),("CURRENT_MODE","3",I),("ADDR","22",I),("ENn_CC","29",I),("ENn_MUX","12",I),("VBUS_DET","5",I),None,("SDA/OUT1","25",D),("SCL/OUT2","26",D)],
 [("TX1p","17",D),("TX1n","16",D),("RX1p","15",D),("RX1n","14",D),("TX2p","21",D),("TX2n","20",D),("RX2p","19",D),("RX2n","18",D),None,("CC1","2",D),("CC2","1",D),None,("ID","27",O),("DIR","11",O),("INT_N/OUT3","23",O),("VCONN_FAULT_N","24",O)],
 [("VDD5","30",-7.62,P),("VCC33","8",7.62,P)],[("GND","[13,28,31]",-5.08,P)],15.24,"usb type-c mux"))
syms.append(box("2N7002K","Q","Package_TO_SOT_SMD:SOT-23","https://pcbparts.dev/mcp/datasheet/C22379475","N-MOSFET 60V, logic level","2N7002K","hongjiacheng",
 [("G","1",I)],[("D","3",A)],[],[("S","2",0,A)],5.08,"nmos"))
syms.append(box("TPS2553","U","Package_TO_SOT_SMD:SOT-23-6","https://www.ti.com/lit/ds/symlink/tps2553.pdf","Adjustable-limit port switch, active-high enable, open-drain fault","TPS2553DBVR","Texas Instruments",
 [("EN","3",I)],[("~{FAULT}","4",O),("OUT","6",PO),("ILIM","5",A)],[("IN","1",0,P)],[("GND","2",0,P)],7.62,"usb power switch"))
syms.append(box("USB_A3","J","usb-c-hub-out:USB_A_Hroparts_U-A-39SS-W-1","https://pcbparts.dev/mcp/datasheet/C2689987","USB 3 type A receptacle, 9 contacts plus shell","U-A-39SS-W-1","Korean Hroparts",
 [],[("VBUS","1",A),("D-","2",A),("D+","3",A),("GND","4",A),("SSRX-","5",A),("SSRX+","6",A),("GND","7",A),("SSTX-","8",A),("SSTX+","9",A),("SHIELD","10",A),("SHIELD","11",A)],[],[],7.62,"usb a connector"))
syms.append(box("RTL8153B","U","Package_DFN_QFN:QFN-40-1EP_5x5mm_P0.4mm_EP3.6x3.6mm","https://pcbparts.dev/mcp/datasheet/C2802072","USB 3.0 to gigabit Ethernet","RTL8153B-VB-CG","Realtek",
 [("U2DP","18",D),("U2DM","17",D),("U3SSTXP","13",O),("U3SSTXN","12",O),("U3SSRXP","16",I),("U3SSRXN","15",I),None,("EEDI/SPISDI/ENSWREG","25",I),None,("REGOUT","28",PO),None,("RSET","38",A),None,("VDD5","21",P),("VDDREG5","27",P),None,None,("DVDD10_UPS","22",PO),None,None,None,("CKXTAL1","35",I),("CKXTAL2","36",O)],
 [("MDIP0","1",D),("MDIN0","2",D),("MDIP1","4",D),("MDIN1","5",D),("MDIP2","6",D),("MDIN2","7",D),("MDIP3","9",D),("MDIN3","10",D),None,("LED0/SPICSB","32",D),("EESK/LED1/SPISCK","30",D),("EEDO/LED2/GPIO","24",D),("EECS","31",D)],
 [("AVDD10","[3,8,37]",-25.4,P),("DVDD10","34",-17.78,P),("U3VDD10","14",-15.24,P),("U2VDD10","19",-12.7,P),("AVDD33","[11,39,40]",-2.54,P),("AVDD33_LDO","20",5.08,PO),("DVDD33","[23,33]",7.62,P),("VDDREG33","26",12.7,P)],[("GND","[29,41]",0,P)],27.94,"ethernet",h=38.1))
syms.append(box("J0G-0001NL","J","usb-c-hub-out:RJ45_Pulse_J0G-0001NL","https://pcbparts.dev/mcp/datasheet/C5157158","Gigabit magjack, internal 75 Ohm terminations and 1 nF 2 kV to shield","J0G-0001NL","Pulse",
 [("TRD1+","11",A),("TRD1-","10",A),("TRD2+","4",A),("TRD2-","5",A),("TRD3+","3",A),("TRD3-","2",A),("TRD4+","8",A),("TRD4-","9",A),None,("TRCT1","12",A),("TRCT2","6",A),("TRCT3","1",A),("TRCT4","7",A)],
 [("COM+","16",A),("YEL+","14",A),None,("SHIELD","18",A),("SHIELD","19",A),None,("GRN-","17",A),("ORN-","15",A),("YEL-","13",A)],[],[],10.16,"rj45 ethernet"))
open(os.path.join(LIB,"usb-c-hub-out.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib_out")\n  (generator_version "10.0")\n'+"".join(syms)+")\n")
# ---------- footprints from the fab's land data ----------
PD=os.path.join(LIB,"usb-c-hub-out.pretty"); os.makedirs(PD,exist_ok=True)
import uuid
NS=uuid.UUID("c1f4d7e2-9b0a-4e77-8a55-6e2f3a10b779")
def U(s): return str(uuid.uuid5(NS,s))
def fp(name,desc,pads,box_,thru=False):
    x0,y0,x1,y1=box_
    a="through_hole" if thru else "smd"
    o=f'(footprint "{name}"\n  (version 20241229)\n  (generator "gen_lib_out")\n  (generator_version "10.0")\n  (layer "F.Cu")\n  (descr "{desc}")\n  (attr {a})\n'
    o+=f'  (property "Reference" "REF**" (at 0 {y0-1.5} 0) (layer "F.SilkS") (uuid "{U(name+"r")}") (effects (font (size 1 1) (thickness 0.15))))\n'
    o+=f'  (property "Value" "{name}" (at 0 {y1+1.5} 0) (layer "F.Fab") (uuid "{U(name+"v")}") (effects (font (size 1 1) (thickness 0.15))))\n'
    for l,w in (("F.CrtYd",0.05),("F.Fab",0.1)):
        o+=f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill no) (layer "{l}") (uuid "{U(name+l)}"))\n'
    for i,e in enumerate(pads): o+=pad_txt(name,i,e)
    o+='  (embedded_fonts no)\n)\n'
    open(os.path.join(PD,name+".kicad_mod"),"w").write(o)
def pad_txt(name,i,e):
    num,x,y,kind,a,b=e
    u=U(f"{name}{i}")
    if kind=="smd": return f'  (pad "{num}" smd rect (at {x} {y}) (size {a} {b}) (layers "F.Cu" "F.Mask" "F.Paste") (uuid "{u}"))\n'
    if kind=="th": return f'  (pad "{num}" thru_hole circle (at {x} {y}) (size {a} {a}) (drill {b}) (layers "*.Cu" "*.Mask") (uuid "{u}"))\n'
    return f'  (pad "" np_thru_hole circle (at {x} {y}) (size {a} {a}) (drill {a}) (layers "*.Cu" "*.Mask") (uuid "{u}"))\n'
A_=[(1,-3),(2,-1),(3,1),(4,3),(5,4),(6,2),(7,0),(8,-2),(9,-4)]
fp("USB_A_Hroparts_U-A-39SS-W-1","USB 3 type A, Hroparts U-A-39SS-W-1, from the fab's land data",[(n,x,-0.35,"smd",0.7,1.6) for n,x in A_]+[(10,7.1,0.35,"smd",2,3),(11,-7.1,0.35,"smd",2,3)],(-8.5,-1.5,8.5,15))
S=[(1,-5.08,6.473),(2,-3.048,6.473),(3,-1.016,6.473),(4,1.016,6.473),(5,3.048,6.473),(6,5.08,6.473),(7,-6.096,9.017),(8,-4.064,9.017),(9,-2.032,9.017),(10,2.032,9.017),(11,4.064,9.017),(12,6.096,9.017)]
LEDS=[(13,-7.518,-6.477),(14,-7.518,-9.017),(15,7.518,-3.937),(16,7.518,-6.477),(17,7.518,-9.017)]
fp("RJ45_Pulse_J0G-0001NL","Pulse J0G-0001NL magjack, fab land data plus the 3.2 mm alignment holes from Pulse J423.D",
   [(n,x,y,"th",1.5,0.89) for n,x,y in S]+[(n,x,y,"th",2,1.27) for n,x,y in LEDS]+[(18,-8.788,-0.127,"th",2.5,1.7),(19,8.788,-0.127,"th",2.5,1.7),("",-4.825,-0.127,"np",3.2,3.2),("",4.825,-0.127,"np",3.2,3.2)],(-10.5,-10.5,10.5,10.5),thru=True)
print("out library and footprints written")
