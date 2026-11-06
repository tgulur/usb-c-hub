#!/usr/bin/env python3
"""Generates lib/usb-c-hub.kicad_sym and lib/usb-c-hub.pretty from datasheet values.
Land patterns: TI RSH0056E (TPS65987D SLVSES1D), TI DRR0012F (LM74720-Q1 SLVSFH8B), Littelfuse 451/453."""
import os, uuid, math, re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
LIB=os.path.join(ROOT,"lib"); NS=uuid.UUID("3b7d7a9e-5a54-4a39-9a2b-4cf0d7a1c111")
U=lambda s:str(uuid.uuid5(NS,s))
STD="/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"

# ---------- symbols ----------
def prop(n,v,x=0,y=0,hide=False,just=""):
    h=" (hide yes)" if hide else ""
    j=f" (justify {just})" if just else ""
    return f'    (property "{n}" "{v}" (at {x} {y} 0) (effects (font (size 1.27 1.27)){j}{h}))\n'
def pin(ty,name,num,x,y,ang,ln=2.54,shape="line",hide=False,stack=False):
    # "[a,b,c]" becomes one visible pin per number, 100 mil apart, unless stack=True (small parts with hidden numbers)
    if num.startswith("[") and not stack:
        o=""
        for i,n in enumerate(num.strip("[]").split(",")):
            xx,yy=(round(x+i*2.54,2),y) if ang in (90,270) else (x,round(y-i*2.54,2))
            o+=pin(ty,name,n,xx,yy,ang,ln,shape,hide)
        return o
    h=" (hide yes)" if hide else ""
    return f'      (pin {ty} {shape} (at {x} {y} {ang}) (length {ln}){h} (name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))\n'
def rect(x0,y0,x1,y1,fill="background"):
    return f'      (rectangle (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.254) (type default)) (fill (type {fill})))\n'
def poly(pts,fill="none",w=0.254):
    p=" ".join(f"(xy {a} {b})" for a,b in pts)
    return f'      (polyline (pts {p}) (stroke (width {w}) (type default)) (fill (type {fill})))\n'
def symbol(name,refp,val,fp,ds,desc,mpn,mfr,body,pins,ref_at,val_at,kw=""):
    s=f'  (symbol "{name}"\n    (pin_names (offset 1.016))\n    (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    s+=prop("Reference",refp,*ref_at,just="left")+prop("Value",val,*val_at,just="left")
    s+=prop("Footprint",fp,hide=True)+prop("Datasheet",ds,hide=True)+prop("Description",desc,hide=True)
    s+=prop("MPN",mpn,hide=True)+prop("Manufacturer",mfr,hide=True)+f'    (property "ki_keywords" "{kw}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
    s+=f'    (symbol "{name}_0_1"\n{body}    )\n    (symbol "{name}_1_1"\n{pins}    )\n  )\n'
    return s
syms=[]

def tps():
    w=48.26; top=43.18
    bot=-35.56
    b=rect(-w,top,w,bot)
    p=""
    names=[("VBUS1","[13,14]","passive"),("VBUS2","[3,4]","passive"),("PP_HV1","[11,12]","passive"),("PP_HV2","[1,2]","passive"),
           ("PP_CABLE","25","power_in"),("VIN_3V3","5","power_in"),("LDO_3V3","9","power_out"),("LDO_1V8","35","power_out")]
    # Spaced so each decoupling capacitor can hang right beside its own pin
    TOPX={"VBUS1":-45.72,"VBUS2":-40.64,"PP_HV1":-35.56,"PP_HV2":-30.48,"PP_CABLE":-12.7,"VIN_3V3":5.08,"LDO_1V8":22.86,"LDO_3V3":40.64}
    for n,num,ty in names:
        p+=pin(ty,n,num,TOPX[n],top+2.54,270)
    for x,(n,num,ty) in zip((-20.32,-5.08,0,12.7),(("GND","[20,45,46,47,51]","power_in"),("PPAD","59","power_in"),("DRAIN1","[8,15,19,58]","passive"),("DRAIN2","[7,52,56,57]","passive"))):
        p+=pin(ty,n,num,x,bot-2.54,90)
    L=[("C_CC1","24"),("C_CC2","26"),None,("C_USB_P/GPIO18","50"),("C_USB_N/GPIO19","53"),None,("ADCIN1","6"),("ADCIN2","10"),("HRESET","44"),None,
       ("I2C1_SCL","27"),("I2C1_SDA","28"),("I2C1_IRQ","29"),None,("I2C2_SCL","32"),("I2C2_SDA","33"),("I2C2_IRQ","34"),None,
       ("I2C3_SCL/GPIO5","21"),("I2C3_SDA/GPIO6","22"),("I2C3_IRQ/GPIO7","23")]
    y=27.94
    for e in L:
        if e: 
            t="input" if e[0] in("ADCIN1","ADCIN2","HRESET") else "bidirectional"
            p+=pin(t,e[0],e[1],-w-2.54,y,0)
        y=round(y-2.54,2)
    R=[("SPI_CS","39"),("SPI_CLK","38"),("SPI_PICO","37"),("SPI_POCI","36"),None,("GPIO0","16"),("GPIO1","17"),("GPIO2","18"),("GPIO3/HPD","30"),("GPIO4","31"),None,
       ("GPIO12","40"),("GPIO13","41"),("GPIO14/PWM","42"),("GPIO15/PWM","43"),None,("GPIO16/PP_EXT1","48"),("GPIO17/PP_EXT2","49"),None,("GPIO20","54"),("GPIO21","55")]
    y=27.94
    for e in R:
        if e: p+=pin("bidirectional",e[0],e[1],w+2.54,y,180)
        y=round(y-2.54,2)
    return symbol("TPS65987DDH","U","TPS65987DDH","usb-c-hub:TI_RSH_VQFN-56_7x7mm_SplitPads","https://www.ti.com/lit/ds/symlink/tps65987d.pdf",
      "USB Type-C and USB PD controller, two integrated 20V 5A power paths, VQFN-56","TPS65987DDHRSHR","Texas Instruments",b,p,(-w,top+1.0),(w-16,bot-1.8),"USB PD Type-C")
syms.append(tps())

def lm():
    # Top pins line up under Q1 and Q2 on sheet 1; SW and OV are one ladder step apart x2
    w=22.86; h=17.78
    b=rect(-w,h,w,-h)
    p=""
    for n,num,x,t in (("A","2",-17.78,"input"),("VSNS","3",-12.7,"input"),("GATE","1",-5.08,"output"),("VS","11",2.54,"power_in"),("C","12",7.62,"input"),("PD","8",15.24,"output")):
        p+=pin(t,n,num,x,h+2.54,270)
    for n,num,y,t in (("SW","4",7.62,"passive"),("OV","5",-2.54,"input")):
        p+=pin(t,n,num,-w-2.54,y,0)
    for n,num,y,t in (("LX","9",10.16,"output"),("CAP","10",5.08,"output"),("EN","6",-5.08,"input")):
        p+=pin(t,n,num,w+2.54,y,180)
    p+=pin("power_in","GND","7",-2.54,-h-2.54,90)
    p+=pin("no_connect","RTN","13",5.08,-h-2.54,90)
    return symbol("LM74720-Q1","U","LM74720-Q1","usb-c-hub:TI_DRR_WSON-12_3x3mm_EP1.06x2.5mm","https://www.ti.com/lit/ds/symlink/lm74720-q1.pdf",
      "Ideal diode controller with back-to-back N-FET drive and active rectification; exposed pad RTN must float","LM74720QDRRRQ1","Texas Instruments",b,p,(-w,h+1.0),(-w,-h-3.0),"ideal diode ORing")
syms.append(lm())

def nfet():
    b =poly([(-2.54,0),(-0.762,0)])+poly([(-0.762,1.905),(-0.762,-1.905)])
    b+=poly([(-0.254,2.032),(-0.254,1.016)])+poly([(-0.254,0.508),(-0.254,-0.508)])+poly([(-0.254,-1.016),(-0.254,-2.032)])
    b+=poly([(-0.254,1.524),(2.54,1.524),(2.54,2.54)])+poly([(-0.254,-1.524),(2.54,-1.524),(2.54,-2.54)])
    b+=poly([(-0.254,0),(1.016,0),(1.016,-1.524)])
    b+=poly([(-0.254,0),(0.508,0.381),(0.508,-0.381),(-0.254,0)],fill="outline")
    b+=poly([(2.54,1.524),(2.54,-1.524)])
    b+=poly([(2.032,0.381),(3.048,0.381)])+poly([(2.54,0.381),(2.032,-0.381),(3.048,-0.381),(2.54,0.381)],fill="outline")
    p=pin("passive","G","4",-5.08,0,0)+pin("passive","D","5",2.54,5.08,270)+pin("passive","S","[1,2,3]",2.54,-5.08,90,stack=True)
    s=symbol("BSC010N04LS6","Q","BSC010N04LS6","Package_TO_SOT_SMD:TDSON-8-1","https://pcbparts.dev/mcp/datasheet/C7220836",
      "N-MOSFET 40V 1 mOhm, PG-TDSON-8; the part's pins 5-8 are the footprint's single drain pad 5","BSC010N04LS6ATMA1","Infineon",b,p,(4.0,1.27),(4.0,-1.27),"NMOS")
    return s.replace("(pin_names (offset 1.016))","(pin_numbers (hide yes))\n    (pin_names (offset 0) (hide yes))")
syms.append(nfet())

def tvs():
    b =poly([(-1.27,-1.27),(1.27,-1.27),(0,1.27),(-1.27,-1.27)],fill="none")
    b+=poly([(-1.778,1.778),(-1.27,1.27),(1.27,1.27),(1.778,0.762)])
    p=pin("passive","IN","[4,5,6]",0,5.08,270,ln=3.81,stack=True)+pin("passive","GND","[1,2,3,7]",0,-5.08,90,ln=3.81,stack=True)
    s=symbol("TVS2200","D","TVS2200","Package_DFN_QFN:DFN-6-1EP_2x2mm_P0.65mm_EP1x1.6mm","https://www.ti.com/lit/ds/symlink/tvs2200.pdf",
      "Flat-clamp 22V surge protection diode, DFN-6 2x2","TVS2200DRVR(ES)","ElecSuper",b,p,(2.54,1.27),(2.54,-1.27),"TVS surge")
    return s.replace("(pin_names (offset 1.016))","(pin_numbers (hide yes))\n    (pin_names (offset 0) (hide yes))")
syms.append(tvs())

def flash():
    w=10.16;h=7.62
    b=rect(-w,h,w,-h)
    p=pin("input","~{CS}","1",-w-2.54,5.08,0)+pin("input","CLK","6",-w-2.54,2.54,0)+pin("input","DI","5",-w-2.54,0,0)
    p+=pin("output","DO","2",w+2.54,5.08,180)+pin("input","~{WP}","3",-w-2.54,-2.54,0)+pin("input","~{HOLD}","7",-w-2.54,-5.08,0)
    p+=pin("power_in","VCC","8",0,h+2.54,270)+pin("power_in","GND","4",0,-h-2.54,90)
    return symbol("W25Q80DVSNIG","U","W25Q80DV","Package_SO:SOIC-8_3.9x4.9mm_P1.27mm","https://www.winbond.com/hq/product/code-storage-flash-memory/serial-nor-flash/",
      "8 Mbit SPI NOR flash, SOIC-8 150 mil","W25Q80DVSNIG","Winbond",b,p,(-w,h+1.0),(-w+11,-h-3.0),"flash SPI")
syms.append(flash())

# Project rail symbols, cloned from KiCad's power:VDD so the arrow style matches
def rail(net):
    t=open(f"{STD}/power.kicad_sym").read()
    i=t.index('(symbol "VDD"'); d=0;j=i
    while True:
        c=t[j]
        if c=='"':
            j=t.index('"',j+1)
        elif c=='(' : d+=1
        elif c==')':
            d-=1
            if d==0: break
        j+=1
    s=t[i:j+1]
    s=s.replace('(symbol "VDD"',f'(symbol "{net}"').replace('(symbol "VDD_',f'(symbol "{net}_').replace('"VDD"',f'"{net}"')
    s=s.replace('Power symbol creates a global label with name',"Rail: creates a global net named")
    return "  "+s+"\n"
for n in ("V_HV","3V3","5V_PORT"): syms.append(rail(n))
open(os.path.join(LIB,"usb-c-hub.kicad_sym"),"w").write('(kicad_symbol_lib\n  (version 20241209)\n  (generator "gen_lib")\n  (generator_version "10.0")\n'+"".join(syms)+")\n")

# ---------- footprints ----------
def fp_prop(n,v,x,y,layer,hide=False,sz=1.0):
    h=" (hide yes)" if hide else ""
    return f'  (property "{n}" "{v}" (at {x} {y} 0) (unlocked yes) (layer "{layer}"){h} (uuid "{U(n+v+str(x))}") (effects (font (size {sz} {sz}) (thickness {sz*0.15:.3f}))))\n'
def line(a,b,c,d,layer,w):
    return f'  (fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{layer}") (uuid "{U(f"{a}{b}{c}{d}{layer}")}"))\n'
def box(x0,y0,x1,y1,layer,w):
    return line(x0,y0,x1,y0,layer,w)+line(x1,y0,x1,y1,layer,w)+line(x1,y1,x0,y1,layer,w)+line(x0,y1,x0,y0,layer,w)
PAD=lambda num,x,y,w,h,layers,shape="roundrect",rr=0.25,tag="":f'  (pad "{num}" smd {shape} (at {round(x,4)} {round(y,4)}) (size {round(w,4)} {round(h,4)}) (layers {layers})'+(f' (roundrect_rratio {rr})' if shape=="roundrect" else "")+f' (uuid "{U(f"{num}{x}{y}{w}{h}{layers}{tag}")}"))\n'
CU='"F.Cu" "F.Mask" "F.Paste"'; EP='"F.Cu" "F.Mask"'
def paste_grid(cx,cy,w,h,nx,ny,cov,gap=0.2):
    """nx x ny paste windows inside a thermal pad at the requested area coverage"""
    k=math.sqrt(cov); tw,th=w*k,h*k
    pw,ph=(tw-(nx-1)*gap)/nx,(th-(ny-1)*gap)/ny
    # correct for gaps so printed area equals coverage
    for _ in range(30):
        area=nx*ny*pw*ph
        s=math.sqrt(cov*w*h/area); pw*=s; ph*=s
    s=""
    for i in range(nx):
        for j in range(ny):
            x=cx+(i-(nx-1)/2)*(pw+gap); y=cy+(j-(ny-1)/2)*(ph+gap)
            s+=PAD("",x,y,pw,ph,'"F.Paste"',rr=0.1,tag=f"p{cx}{cy}")
    return s,nx*ny*pw*ph/(w*h)
def footprint(name,descr,tags,bx,by,cx,cy,pads):
    s=f'(footprint "{name}"\n  (version 20241229)\n  (generator "gen_lib")\n  (generator_version "10.0")\n  (layer "F.Cu")\n  (descr "{descr}")\n  (tags "{tags}")\n'
    s+=fp_prop("Reference","REF**",0,-cy-1.0,"F.SilkS")+fp_prop("Value",name,0,cy+1.0,"F.Fab")
    s+=fp_prop("Datasheet","",0,0,"F.Fab",True)+fp_prop("Description",descr,0,0,"F.Fab",True)
    s+='  (attr smd)\n'
    c=min(bx,by)*0.25
    # fab outline with pin 1 chamfer
    s+=line(-bx+c,-by,bx,-by,"F.Fab",0.1)+line(bx,-by,bx,by,"F.Fab",0.1)+line(bx,by,-bx,by,"F.Fab",0.1)+line(-bx,by,-bx,-by+c,"F.Fab",0.1)+line(-bx,-by+c,-bx+c,-by,"F.Fab",0.1)
    s+=box(-cx,-cy,cx,cy,"F.CrtYd",0.05)
    return s,pads
def finish(s,pads,name,silk=""):
    s+=silk+pads+')\n'
    open(os.path.join(LIB,"usb-c-hub.pretty",name+".kicad_mod"),"w").write(s)

# LM74720-Q1, TI DRR0012F: 12 x 0.62 x 0.25, pitch 0.5, rows 2.78 apart, thermal pad 1.06 x 2.5
name="TI_DRR_WSON-12_3x3mm_EP1.06x2.5mm"
p=""
for i in range(6):
    y=-1.25+i*0.5
    p+=PAD(str(i+1),-1.39,y,0.62,0.25,CU,rr=0.2)
    p+=PAD(str(12-i),1.39,y,0.62,0.25,CU,rr=0.2)
p+=PAD("13",0,0,1.06,2.5,EP,rr=0.05)
g,cov=paste_grid(0,0,1.06,2.5,1,3,0.83,gap=0.15); p+=g
print(name,"paste coverage",round(cov,3))
s,_=footprint(name,"TI WSON-12 DRR0012F, 3x3 mm, pad 13 is RTN and must stay electrically floating, no vias, no plane connection","WSON DRR LM74720",1.5,1.5,1.95,1.75,p)
sk=line(-1.1,-1.61,1.1,-1.61,"F.SilkS",0.12)+line(-1.1,1.61,1.1,1.61,"F.SilkS",0.12)
sk+=f'  (fp_text user "RTN floats" (at 0 3.9 0) (layer "F.Fab") (uuid "{U("rtn")}") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
sk+=f'  (fp_circle (center -1.95 -1.65) (end -1.85 -1.65) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{U("p1lm")}"))\n'
finish(s,p,name,sk)

# TPS65987DDH, TI RSH0056E: 56 x 0.2 x 0.7, pitch 0.4, rows 6.7 apart; pads 57, 58, 59
name="TI_RSH_VQFN-56_7x7mm_SplitPads"
p=""
for i in range(14):
    d=-2.6+i*0.4
    p+=PAD(str(1+i),-3.35,d,0.7,0.2,CU)           # left, top to bottom
    p+=PAD(str(15+i),d,3.35,0.2,0.7,CU)           # bottom, left to right
    p+=PAD(str(29+i),3.35,-d,0.7,0.2,CU)          # right, bottom to top
    p+=PAD(str(43+i),-d,-3.35,0.2,0.7,CU)         # top, right to left
# TI joins pin pairs 1-2, 3-4, 11-12, 13-14 in a U on the inner end; same net in this design
for a in (1,3,11,13):
    y=(-2.6+(a-1)*0.4)+0.2
    p+=PAD(str(a),-3.1,y,0.2,0.6,CU,tag="bar")
p+=PAD("57",-1.875,-1.45,1.75,2.6,EP,rr=0.03)
p+=PAD("58",-1.875,1.475,1.75,2.55,EP,rr=0.03)
p+=PAD("59",1.05,0,3.4,5.5,EP,rr=0.02)
for a,b in ((("57",-1.875,-1.45,1.75,2.6),(2,3)),(("58",-1.875,1.475,1.75,2.55),(2,3)),(("59",1.05,0,3.4,5.5),(3,4))):
    c={"57":0.75,"58":0.75,"59":0.70}[a[0]]
    g,cov=paste_grid(a[1],a[2],a[3],a[4],b[0],b[1],c,gap=0.25); p+=g; print(a[0],"paste coverage",round(cov,3))
s,_=footprint(name,"TI VQFN-56 RSH0056E, 7x7 mm, separate thermal pads 57 and 58 (power path drains) and 59 (ground); add thermal vias at layout","VQFN RSH TPS65987",3.5,3.5,4.0,4.0,p)
sk=""
for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):
    sk+=line(sx*3.61,sy*3.61,sx*3.0,sy*3.61,"F.SilkS",0.12)+line(sx*3.61,sy*3.61,sx*3.61,sy*3.0,"F.SilkS",0.12)
sk+=f'  (fp_circle (center -3.95 -3.3) (end -3.85 -3.3) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS") (uuid "{U("p1tps")}"))\n'
finish(s,p,name,sk)

# Littelfuse 451/453 NANO2, 2410: pads 1.96 x 3.15, gap 2.95, overall 6.86; body 6.10 x 2.69
name="Fuse_2410_6125Metric"
p=PAD("1",-2.455,0,1.96,3.15,CU,rr=0.1)+PAD("2",2.455,0,1.96,3.15,CU,rr=0.1)
s,_=footprint(name,"Littelfuse NANO2 451/453 series 2410 fuse, recommended pad layout 6.86 x 3.15 mm","fuse 2410",3.05,1.345,3.7,1.85,p)
sk=line(-1.2,-1.46,1.2,-1.46,"F.SilkS",0.12)+line(-1.2,1.46,1.2,1.46,"F.SilkS",0.12)
finish(s,p,name,sk)
print("library written")
