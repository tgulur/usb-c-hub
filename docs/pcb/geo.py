#!/usr/bin/env python3
# Reads saved board: footprint position, courtyard bbox, pads with nets
import re,sys,json
def parse(t):
    st=[[]]
    for k in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t):
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
un=lambda s:s.strip('"') if isinstance(s,str) else s
get=lambda n,k:next((y for y in n if isinstance(y,list) and y and y[0]==k),None)
OX,OY=50,50
def load(path):
    t=parse(open(path).read()); out={}
    import math
    for f in t[1:]:
        if not(isinstance(f,list) and f and f[0]=="footprint" and get(f,"transform")): continue
        T=get(f,"transform"); at=get(T,"translate"); x,y=float(at[1]),float(at[2]); a=float(get(T,"rotate")[1]); sc=get(T,"scale"); SY=float(sc[2]) if sc else 1
        lay=un(get(f,"layer")[1]); ref=next(un(p[2]) for p in f if isinstance(p,list) and p[0]=="property" and un(p[1])=="Reference")
        r=math.radians(a)
        def W(px,py):
            py=py*SY
            return (x+px*math.cos(r)+py*math.sin(r)-OX, y-px*math.sin(r)+py*math.cos(r)-OY)
        pads=[]
        for p in f:
            if isinstance(p,list) and p[0]=="pad":
                pa=get(p,"at"); s=get(p,"size"); n=get(p,"net")
                w=W(float(pa[1]),float(pa[2])); pr=float(pa[3]) if len(pa)>3 else 0
                sx,sy=float(s[1]),float(s[2])
                if abs(((pr)%180)-90)<1: sx,sy=sy,sx
                nm=un(n[1]) if n else ""
                pads.append(dict(n=un(p[1]),x=round(w[0],3),y=round(w[1],3),sx=sx,sy=sy,net=nm,k=p[2]))
        crt=[]
        for g in f:
            if isinstance(g,list) and g[0] in("fp_line","fp_rect","fp_poly","fp_circle") and get(g,"layer") and "CrtYd" in un(get(g,"layer")[1]):
                for z in g:
                    if isinstance(z,list) and z[0] in("start","end","center"): crt.append(W(float(z[1]),float(z[2])))
                    if isinstance(z,list) and z[0]=="pts":
                        for q in z[1:]: crt.append(W(float(q[1]),float(q[2])))
        bb=(min(c[0] for c in crt),min(c[1] for c in crt),max(c[0] for c in crt),max(c[1] for c in crt)) if crt else None
        out[ref]=dict(x=x-OX,y=y-OY,a=a,side=lay[0],pads=pads,bb=bb)
    return out
if __name__=="__main__":
    d=load(sys.argv[1])
    for r in sys.argv[2:]:
        c=d[r]; print(r,c['x'],c['y'],c['a'],c['side'],'bb',[round(v,2) for v in c['bb']])
        for p in c['pads']: print('   ',p['n'],p['x'],p['y'],p['sx'],p['sy'],p['net'].split('/')[-1])
