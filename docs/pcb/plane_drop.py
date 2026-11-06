#!/usr/bin/env python3
"""Estimates DC drop across the L4 5V_PORT plane from U10's vias to each port switch, by solving the plane as a resistor grid.
Antipads smaller than the grid are not modelled, so results lean optimistic. Usage: plane_drop.py <board>"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import connectivity as C,geo
import numpy as np
seg,via,fill=C.load(sys.argv[1]); g=geo.load(sys.argv[1]); Z=[z for z in fill if z["l"]=="In3.Cu" and z["net"]=="5V_PORT"]
h=.5; nx,ny=int(130/h),int(100/h); mask=np.zeros((ny,nx),bool)
for z in Z:
    x0,y0,x1,y1=z["bb"]; P=np.array(z["pts"]); xs,ys=P[:,0],P[:,1]; xe,ye=np.roll(xs,-1),np.roll(ys,-1)
    for j in range(max(int(y0/h),0),min(int(y1/h)+1,ny)):
        y=(j+.5)*h; m=((ys<=y)&(ye>y))|((ye<=y)&(ys>y))
        if m.any():
            xi=np.sort(xs[m]+(y-ys[m])*(xe[m]-xs[m])/(ye[m]-ys[m]))
            for a,b in zip(xi[::2],xi[1::2]): mask[j,max(int(a/h),0):min(int(b/h),nx)]^=True
def node(x,y):
    j,i=int(y/h),int(x/h)
    if mask[j,i]: return j,i
    J,I=np.nonzero(mask); k=np.argmin((J-j)**2+(I-i)**2); return int(J[k]),int(I[k])
SRC=[node(33.0,y) for y in (42.8,43.6,44.4,45.2)]
def pad5(r): return next((p["x"],p["y"]) for p in g[r]["pads"] if p["net"]=="5V_PORT")
L=[("U14","USB-C 1",1.5),("U15","USB-C 2",1.5),("U16","USB-A 1",.9),("U37","USB-A 2",.9)]
f=np.zeros_like(mask,float)
for r,_,I in L: j,i=node(*pad5(r)); f[j,i]+=I
fixed=np.zeros_like(mask)
for j,i in SRC: fixed[j,i]=True
free=mask&~fixed
def A(v):
    o=np.zeros_like(v)
    for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)):
        n=np.roll(v,sh,axis=ax); nm=np.roll(mask,sh,axis=ax)
        o+=np.where(mask&nm,v-n,0.0)
    return o*free
x=np.zeros_like(f); r=f*free; p=r.copy(); rs=(r*r).sum()
for it in range(40000):
    Ap=A(p); a=rs/((p*Ap).sum()); x+=a*p; r-=a*Ap; n=(r*r).sum()
    if n<1e-14: break
    p=r+(n/rs)*p; rs=n
for name,sheet in (("15.2 um inner copper, as in the KiCad stackup",1.13),("35 um inner copper, if the fab offers it",0.49)):
    print(name)
    for ref,lab,I in L:
        j,i=node(*pad5(ref)); print(f"  {lab} ({ref}, {I} A): plane drop {x[j,i]*sheet:.1f} mV")
print("iterations",it,"mask area mm2",round(mask.sum()*h*h))
