#!/usr/bin/env python3
"""Close-ups with net name and width on each track, and the via count per view. Usage: render_closeups.py <board> <prefix>"""
import math,os,subprocess,sys
import pymupdf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"build/renders/stage_u10"); KC=os.environ["KC"]; BRD,PRE=sys.argv[1],sys.argv[2]
k=72/25.4; OX=OY=50; seg,via,_=C.load(BRD); P=lambda x,y:pymupdf.Point((x+OX)*k,(y+OY)*k)
V=[("F.Cu",(17.5,41.5,34,55.5),"U10_F",1000,["F.Cu","F.Fab"]),("B.Cu",(3,44,34,64),"U10_B",600,["B.Cu"]),("F.Cu",(74,64.5,90,85.5),"J4_U25_U7_F",800,["F.Cu","F.Fab"])]
for lay,box,name,dpi,layers in V:
    pdf=f"/tmp/view/cl_{PRE}_{name}.pdf"; subprocess.run([KC,"pcb","export","pdf","--layers",",".join(layers+["Edge.Cuts"]),"--mode-single","-o",pdf,BRD],capture_output=True,check=True)
    d=pymupdf.open(pdf); pg=d[0]; used=[]; S=(box[2]-box[0])/58
    inb=lambda p:box[0]<p[0]<box[2] and box[1]<p[1]<box[3]
    for s in seg:
        if s["l"]!=lay or math.dist(s["a"],s["b"])<(.45 if lay=="F.Cu" else 2): continue
        m=((s["a"][0]+s["b"][0])/2,(s["a"][1]+s["b"][1])/2)
        if not inb(m) or any(math.dist(m,u)<S*3 for u in used): continue
        used.append(m); txt=f'{s["net"].split("/")[-1].replace("USB3_A1_","")} {s["w"]:g}'; sz=S*.95
        r=pymupdf.Rect(P(*m).x,P(*m).y-sz*k,P(*m).x+len(txt)*sz*.5*k,P(*m).y+sz*.25*k); pg.draw_rect(r,color=None,fill=(1,1,.8),fill_opacity=.8,overlay=True); pg.insert_text(P(*m),txt,fontsize=sz*k,color=(0,0,.5),overlay=True)
    nv=sum(1 for v in via if inb(v["p"])); txt=f'{PRE} {lay}: {sum(1 for s in seg if s["l"]==lay and inb(s["a"]))} track segments, {nv} vias in view'
    q=(box[0]+.2,box[1]+S*1.5); pg.draw_rect(pymupdf.Rect(P(*q).x,P(*q).y-S*1.3*k,P(*q).x+len(txt)*S*.62*k,P(*q).y+S*.3*k),color=None,fill=(1,1,1),overlay=True); pg.insert_text(P(*q),txt,fontsize=S*1.2*k,color=(0,0,0),overlay=True)
    pg.get_pixmap(dpi=dpi,clip=pymupdf.Rect((box[0]+OX)*k,(box[1]+OY)*k,(box[2]+OX)*k,(box[3]+OY)*k)).save(os.path.join(OUT,f"{PRE}_{name}.png"))
print("ok")
