#!/usr/bin/env python3
"""Close-ups drawn from the board data: only the named copper layers, with chosen nets in colour and all else grey, a 1 mm scale bar, pad numbers.
Usage: render_nets.py <board> <prefix> <out dir>"""
import math,os,re,sys
import pymupdf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C,geo
B,PRE,OUT=sys.argv[1:4]; seg,via,fill=C.load(B); g=geo.load(B); os.makedirs(OUT,exist_ok=True)
GREY=(.78,.78,.78); RED=(.85,.1,.1); BLU=(.1,.3,.9); GRN=(.1,.6,.2); ORG=(.95,.55,.05); PUR=(.55,.2,.75); CYA=(0,.65,.75); BRN=(.5,.3,.1)
def u10col(net,w=0):
    n=net.split("/")[-1]
    if n in("BB_SW1","BB_SW2"): return ORG
    if n=="V_HV": return RED
    if n=="GND": return GRN
    if n in("PORT_RAW","5V_PORT"): return CYA if w==.15 else BLU
    if n in("Q3_G","Q4_G"): return PUR
    if n in("INA_P","INA_N"): return CYA
    if n.startswith("BB_") or n=="PORT_RAIL_PG": return BRN
    return GREY
def paircol(net,w=0): return RED if net.endswith("A1_RX_P") else BLU if net.endswith("A1_RX_N") else GREY
LEG_U10=[("Switch nodes SW1, SW2",ORG),("V_HV",RED),("GND, PGND and AGND",GRN),("PORT_RAW, 5V_PORT power",BLU),("Kelvin and INA sense 0.15 mm",CYA),("Gates",PUR),("U10 control",BRN)]
LEG_P=[("USB3_A1_RX_P",RED),("USB3_A1_RX_N",BLU),("Other copper",GREY)]
def view(name,layers,box,col,leg,s,fills=True,note="",numrefs=()):
    W,H=(box[2]-box[0])*s,(box[3]-box[1])*s+34; d=pymupdf.open(); pg=d.new_page(width=W,height=H)
    P=lambda x,y:pymupdf.Point((x-box[0])*s,(y-box[1])*s+34)
    for z in fill:
        if fills and z["l"] in layers:
            b=z["bb"]
            if b[2]<box[0] or b[0]>box[2] or b[3]<box[1] or b[1]>box[3]: continue
            c=col(z["net"]); c2=c if c!=GREY else (.9,.9,.9)
            sh=pg.new_shape(); sh.draw_polyline([P(*q) for q in z["pts"]+z["pts"][:1]]); sh.finish(color=None,fill=tuple(1-(1-v)*.45 for v in c2),even_odd=True,width=0); sh.commit()
    for r,c in g.items():
        if ("F.Cu" in layers and c["side"]=="F") or ("B.Cu" in layers and c["side"]=="B"):
            for p in c["pads"]:
                if p["sx"]<.1 or not p["n"]: continue
                x,y=p["x"],p["y"]
                if box[0]-1<x<box[2]+1 and box[1]-1<y<box[3]+1:
                    pg.draw_rect(pymupdf.Rect(P(x-p["sx"]/2,y-p["sy"]/2),P(x+p["sx"]/2,y+p["sy"]/2)),color=(.3,.3,.3),width=.3,fill=col(p["net"]))
                    if r in numrefs: pg.insert_text(P(x-.12,y+.06),p["n"],fontsize=max(.28*s,5),color=(1,1,1))
    for t in seg:
        if t["l"] in layers: pg.draw_line(P(*t["a"]),P(*t["b"]),color=col(t["net"],t["w"]),width=t["w"]*s,lineCap=1)
    for v in via:
        if box[0]<v["p"][0]<box[2] and box[1]<v["p"][1]<box[3]:
            pg.draw_circle(P(*v["p"]),v["r"]*s,color=(0,0,0),width=.4,fill=col(v["net"])); pg.draw_circle(P(*v["p"]),.15*s,color=None,fill=(1,1,1))
    pg.draw_rect(pymupdf.Rect(0,0,W,34),color=None,fill=(1,1,1))
    pg.insert_text((4,11),f"{PRE}: {name} | layers {', '.join(layers)} | {note}",fontsize=9)
    x=4
    for t,c in leg:
        pg.draw_rect(pymupdf.Rect(x,17,x+9,26),color=None,fill=c); pg.insert_text((x+11,25),t,fontsize=8); x+=17+len(t)*4.7
    pg.draw_line((W-s-6,28),(W-6,28),color=(0,0,0),width=2); pg.insert_text((W-s-6,24),"1 mm",fontsize=8)
    pg.get_pixmap(alpha=False,dpi=int(72*1.4)).save(os.path.join(OUT,f"{PRE}_{name}.png"))
UB=(17.5,41.5,34.5,56); PB=(74.5,64.5,90,85.2)
view("U10_top",["F.Cu"],UB,u10col,LEG_U10,70,note="native view, x70",numrefs=("U10",))
view("U10_L3",["In2.Cu"],UB,u10col,LEG_U10,50,fills=False,note="zones hidden: AGND link, ISP/ISN, PG")
view("U10_L2",["In1.Cu"],(3,41.5,34.5,64),u10col,LEG_U10,34,note="return plane: white holes are via antipads")
view("U10_bottom",["B.Cu"],(3,44,34.5,64),u10col,LEG_U10,34,note="seen from the top")
view("pair_top",["F.Cu"],PB,paircol,LEG_P,48,fills=False,note="J4 to U25 to U7, zones hidden",numrefs=("J4","U25","U26"))
view("pair_breakout",["F.Cu"],(79.5,79.8,89,85),paircol,LEG_P,120,fills=False,note="J4 breakout and U25 lands",numrefs=("J4","U25","U26"))
view("pair_L2",["In1.Cu"],PB,lambda n,w=0:(GRN if n=="GND" else paircol(n)),[("L2 GND",GRN)],30,note="reference plane")
