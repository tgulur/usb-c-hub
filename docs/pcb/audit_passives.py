#!/usr/bin/env python3
"""Distance from each passive pad to the IC or connector pin it shares a net with. A placement measure, not a routed one.
Usage: audit_passives.py <geo module dir> <board> <csv>"""
import sys,math,csv,re
sys.path.insert(0,sys.argv[1]); import geo
g=geo.load(sys.argv[2]); RAIL=re.compile(r'^(GND|3V3|5V_PORT|V_HV|1V15_CORE|1V2_VIDEO)$|VDD|VCC|LDO|VBUS|_1V|_3V|_5V',re.I)
rows=[]
isic=lambda r:re.match(r'^(U|J|Y|X)\d',r)
for r,c in g.items():
    if not re.match(r'^(C|R|L|FB|D)\d',r) or len(c['pads'])!=2: continue
    a,b=c['pads']; 
    nets=[a['net'],b['net']]; 
    if '' in nets or any('unconnected' in n for n in nets): continue
    gnd=[n=='GND' for n in nets]
    kind='decoupler' if r[0]=='C' and any(gnd) and any(RAIL.search(n) for n in nets if n!='GND') else ('diode' if r[0]=='D' else ('feedback' if any(re.search(r'_FB|FB_|FBK',n) for n in nets) else ('series/term' if r[0] in 'RL' else 'other')))
    best=None
    for p in c['pads']:
        if p['net']=='GND': continue
        for q,d in g.items():
            if q==r or not isic(q): continue
            for s in d['pads']:
                if s['net']==p['net']:
                    x=math.dist((p['x'],p['y']),(s['x'],s['y']))
                    if not best or x<best[0]: best=(x,q,s['n'],p['net'])
    if best: rows.append((kind,r,c['side'],round(best[0],2),best[1],best[2],best[3].split('/')[-1]))
rows.sort(key=lambda v:(v[0],-v[3]))
csv.writer(open(sys.argv[3],'w')).writerows([('kind','part','side','mm to nearest IC/connector pin on same net','to part','pin','net')]+rows)
import collections
L=dict(decoupler=3.0,feedback=3.0)
for k in ('decoupler','feedback','diode','series/term','other'):
    v=[x for x in rows if x[0]==k]; lim=L.get(k,6.0); f=[x for x in v if x[3]>lim]
    print(k,'n',len(v),'median',sorted(x[3] for x in v)[len(v)//2] if v else '-','over',lim,'mm:',len(f)); print('  ',[(x[1],x[3],x[4]+'.'+x[5],x[6][:12]) for x in f[:14]])
for r in ('Y1','Y2','Y3'):
    if r in g:
        print(r,[(p['n'],p['net'].split('/')[-1]) for p in g[r]['pads']][:4])
for ref in [k for k in g if re.match(r'^Y\d',k)]:
    for p in g[ref]['pads']:
        for q,d in g.items():
            if q==ref: continue
            for s in d['pads']:
                if s['net']==p['net'] and p['net'] not in('','GND'): print(' xtal',ref,p['n'],'->',q,s['n'],round(math.dist((p['x'],p['y']),(s['x'],s['y'])),2),p['net'].split('/')[-1])

# ESD ICs: every protected pin to its connector pin
t=open(sys.argv[4]).read() if len(sys.argv)>4 else ''
esd=[m.group(1) for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "(?:TPD|ESD|PESD)[^"]*"\)',t)]
for r in sorted(esd):
    best={}
    for p in g[r]['pads']:
        if p['net'] in ('','GND') or 'unconnected' in p['net']: continue
        for q,d in g.items():
            if q[0]=='J':
                for s_ in d['pads']:
                    if s_['net']==p['net']:
                        x=math.dist((p['x'],p['y']),(s_['x'],s_['y'])); 
                        if p['n'] not in best or x<best[p['n']][0]: best[p['n']]=(round(x,1),q+'.'+s_['n'])
    v=[b[0] for b in best.values()]
    print(' esd',r,g[r]['side'],'worst',max(v) if v else None,'to',max(best.values())[1] if v else None,'pins',len(v))
