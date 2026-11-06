#!/usr/bin/env python3
"""Annotated copper views of the U10 stage and the dimensioned J7/H3 edge view, from the saved board.
Usage: PYTHONPATH=<dir with pymupdf> render_stage_u10.py"""
import os,subprocess,sys,math
import pymupdf
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
BRD=os.path.join(ROOT,"usb-c-hub.kicad_pcb"); OUT=os.path.join(ROOT,"build/renders/stage_u10"); KC=os.environ["KC"]; os.makedirs(OUT,exist_ok=True)
k=72/25.4; OX=OY=50; RED=(.85,0,0); BLU=(0,.25,.85); MAG=(.75,0,.75); GRN=(0,.55,.15); BLK=(0,0,0); ORG=(.9,.45,0)
def export(name,layers):
    p=f"/tmp/view/{name}.pdf"
    subprocess.run([KC,"pcb","export","pdf","--layers",",".join(layers+["Edge.Cuts"]),"--mode-single","-o",p,BRD],capture_output=True,check=True)
    return pymupdf.open(p)
P=lambda x,y:pymupdf.Point((x+OX)*k,(y+OY)*k)
def line(pg,pts,c,w=.25,close=False):
    q=[P(*p) for p in pts]+([P(*pts[0])] if close else [])
    pg.draw_polyline(q,color=c,width=w*k)
def label(pg,x,y,s,c=BLK,size=.8):
    r=pymupdf.Rect(P(x,y).x,P(x,y).y-size*k,P(x,y).x+len(s)*size*.56*k,P(x,y).y+size*.25*k)
    pg.draw_rect(r,color=None,fill=(1,1,1),fill_opacity=.85,overlay=True)
    pg.insert_text(P(x,y),s,fontsize=size*k,color=c,overlay=True)
def shot(pg,box,name,dpi=220):
    r=pymupdf.Rect((box[0]+OX)*k,(box[1]+OY)*k,(box[2]+OX)*k,(box[3]+OY)*k)
    pg.get_pixmap(dpi=dpi,clip=r).save(os.path.join(OUT,name))
BOX=(2.5,39.5,37,66)
BUCK=[(12.55,57.78),(11.0,58.6),(9.15,60.24),(5.6,59.6),(5.6,57.2),(7.85,54.58),(11.4,55.2),(12.55,56.82)]
OUTL=[(22.0,47.38),(25.2,46.8),(25.2,48.7),(22.0,48.62),(22.0,48.0)]
BOOT2=[(20.05,46.95),(19.37,46.95),(18.41,46.95),(18.75,47.6),(20.05,47.75),(20.05,46.95)]
BOOT1=[(20.05,48.25),(19.37,48.65),(18.41,48.65),(18.41,49.3),(19.5,49.55),(20.05,49.05),(20.05,48.25)]
top=export("f",["F.Cu","F.Fab"]); pg=top[0]
line(pg,BUCK,RED,.22,True); line(pg,OUTL,BLU,.16,True); line(pg,BOOT2,MAG,.08); line(pg,BOOT1,MAG,.08)
label(pg,9.0,63.2+1.6,"Red: buck loop, C305/C301 > Q3 > SW1 > Q4 > PGND",RED)
label(pg,19.5,55.4,"Blue: boost/output loop, pad 25 > 26 > C309 > PGND > pad 24",BLU,.55)
label(pg,14.0,45.2,"Magenta: BOOT1, BOOT2",MAG,.6)
label(pg,3.0,49.6,"SW1 pour",ORG,.7); label(pg,15.7,45.9-.8+1.6,"SW2",ORG,.6)
label(pg,21.0,40.5,"Kelvin taps on R301 inner edges",GRN,.55)
shot(pg,BOX,"top_F.Cu_annotated.png",900)
pg=top[0]
label(pg,18.2,53.4,"C325: V_HV via then L4; GND vias to L2",GRN,.4)
shot(pg,(17.5,41.5,34,55.5),"close_U10_C325_vias_Kelvin.png",1100)
label(pg,80.5,85.9-1.4,"USB3_A1_RX: P 6.03 mm, N 7.54 mm, F.Cu over L2",GRN,.35)
shot(pg,(78.5,80.8,89.5,85.8),"close_escape_USB3_A1_RX.png",1200)
bot=export("b",["B.Cu"]); pg=bot[0]
label(pg,8,48.7,"Seen from the top. Q3 gate (lower) and SW1 return (upper) run as a pair",BLK,.7)
label(pg,24.8,45.3,"VOUT area: 2 bar vias + 3 band vias",GRN,.6)
shot(pg,BOX,"bottom_B.Cu_seen_from_top.png",800)
for nm,lay,txt in (("L2_In1.Cu","In1.Cu","L2 GND, under the stage: via antipads only"),("L3_In2.Cu","In2.Cu","L3: AGND link, ISP/ISN pair, PORT_RAIL_PG"),("L4_In3.Cu","In3.Cu","L4: V_HV / 5V_PORT split; ISN antipads"),("L5_In4.Cu","In4.Cu","L5 GND: via antipads only")):
    d=export(nm,[lay]); pg=d[0]
    line(pg,BUCK,RED,.14,True); line(pg,OUTL,BLU,.1,True)
    label(pg,3,65.3,txt,BLK,.9)
    shot(pg,BOX,nm+".png",600)
# J7/H3 edge view
d=export("j7",["F.Cu","F.Fab","F.CrtYd"]); pg=d[0]
J=dict(x0=9.5,x1=30.5,y0=79.0,yb=100.0,cx=20.0,hx=4.5,hy=95.5,hr=2.5,hd=1.35)
BAND=[(7.5,84.63),(34.5,84.63),(34.5,100),(32.5,100),(32.5,86.63),(9.5,86.63),(9.5,100),(7.5,100)]
def dim(x0,y0,x1,y1,s,off=(0,0),c=BLU):
    pg.draw_line(P(x0,y0),P(x1,y1),color=c,width=.08*k)
    for (a,b),(u,v) in (((x0,y0),(x1,y1)),((x1,y1),(x0,y0))):
        L=math.hypot(u-a,v-b); ux,uy=(u-a)/L,(v-b)/L
        pg.draw_line(P(a,b),P(a+.5*ux+.2*uy,b+.5*uy-.2*ux),color=c,width=.08*k); pg.draw_line(P(a,b),P(a+.5*ux-.2*uy,b+.5*uy+.2*ux),color=c,width=.08*k)
    label(pg,(x0+x1)/2+off[0],(y0+y1)/2+off[1],s,c,.75)
pg.draw_polyline([P(*q) for q in BAND+BAND[:1]],color=ORG,width=.12*k,dashes="[4 3] 0",fill=ORG,fill_opacity=.12)
label(pg,11,85.9,"2 mm J7 band: no pours; functional separation, not safety isolation",ORG,.6)
dim(0,102.0,J["hx"],102.0,"4.5",(-.6,-.3)); dim(0,103.3,J["x0"],103.3,"9.5 to J7 courtyard",(-3.5,-.3)); dim(0,104.6,J["cx"],104.6,"20.0 to J7 centre (provisional)",(-7,-.3)); dim(J["x0"],102.0,J["x1"],102.0,"J7 courtyard 21.0",(-3,-.3))
dim(J["hx"]+J["hr"],92.3,J["x0"],92.3,"2.5",(-.55,-.3)); dim(J["hx"],J["hy"],J["hx"],100,"4.5",(.3,.3))
label(pg,0.3,84.0,"H3: M2.5, 5.0 pad, 2.7 drill",BLK,.6)
label(pg,30.2,102.0,"C1026/R1008 bridge the band: CHASSIS pad inside, GND pad outside",GRN,.55)
shot(pg,(-1,74.5,46,106),"J7_H3_edge_dimensions.png",550)
print(os.listdir(OUT))
