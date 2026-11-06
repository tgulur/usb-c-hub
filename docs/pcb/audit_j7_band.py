#!/usr/bin/env python3
"""Lists every track and via in the 2 mm J7 band (gen_board.py keep("J7 chassis barrier")). The band stops pours only,
so crossings are checked here. Named exceptions: J7's LED anode and cathode nets; CHASSIS itself stays allowed.
Also lists pads in the band. Usage: audit_j7_band.py <board> <geo module dir>; exit 1 on an unnamed crossing."""
import re,sys
OX=OY=50
BANDS=[(7.5,84.63,9.5,100),(32.5,84.63,34.5,100),(7.5,84.63,34.5,86.63)]
ALLOWED={"3V3","/ethernet/J7_YEL","/ethernet/J7_ORN","/ethernet/J7_GRN","/ethernet/CHASSIS"}
t=open(sys.argv[1]).read(); bad=ok=n=0
def hit(x,y): return any(a<=x<=c and b<=y<=d for a,b,c,d in BANDS)
for m in re.finditer(r'\(segment\s+\(start ([\d.]+) ([\d.]+)\)\s+\(end ([\d.]+) ([\d.]+)\).*?\(net "?([^")]*)"?\)',t,re.S):
    x0,y0,x1,y1=[float(v)-OX for v in m.groups()[:4]]; net=m.group(5); n+=1
    if any(hit(x0+(x1-x0)*i/40,y0+(y1-y0)*i/40) for i in range(41)):
        if net in ALLOWED: ok+=1; print("named",net,x0,y0,x1,y1)
        else: bad+=1; print("UNNAMED",net,x0,y0,x1,y1)
for m in re.finditer(r'\(via\s.*?\(at ([\d.]+) ([\d.]+)\).*?\(net "?([^")]*)"?\)',t,re.S):
    x,y=float(m.group(1))-OX,float(m.group(2))-OY; net=m.group(3); n+=1
    if hit(x,y):
        if net in ALLOWED: ok+=1; print("named via",net,x,y)
        else: bad+=1; print("UNNAMED via",net,x,y)
sys.path.insert(0,sys.argv[2]); import geo
for r,c in geo.load(sys.argv[1]).items():
    for p in c['pads']:
        if p['net'] and p['n'] and any(a-p['sx']/2<=p['x']<=e+p['sx']/2 and b-p['sy']/2<=p['y']<=d+p['sy']/2 for a,b,e,d in BANDS):
            print("pad",r,p['n'],p['net'],round(p['x'],2),round(p['y'],2),"named" if p['net'] in ALLOWED or p['net']=="GND" else "UNNAMED")
print(f"checked {n} tracks and vias: {ok} named crossings, {bad} unnamed"); sys.exit(1 if bad else 0)
