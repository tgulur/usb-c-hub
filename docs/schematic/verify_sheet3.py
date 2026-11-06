#!/usr/bin/env python3
"""Exports the netlist from the drawn schematic and compares all nets with expected.json from gen_sheet3.py."""
import json,os,re,subprocess,sys
F=sys.argv[1]; KC="/Users/tgulur/.backplane-bend/kicad/10.99.0-bp.6/bin/kicad-cli"
out=sys.argv[2] if len(sys.argv)>2 else os.path.join(F,"exported.net")
exp=json.load(open(sys.argv[3] if len(sys.argv)>3 else os.path.join(F,"expected.json")))
subprocess.run([KC,"sch","export","netlist","--format","kicadsexpr","-o",out,os.path.join(F,"usb-c-hub.kicad_sch")],capture_output=True,text=True)
txt=open(out).read()
def parse(t):
    toks=re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t); st=[[]]
    for k in toks:
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
tree=parse(txt); sec={x[0]:x for x in tree[1:] if isinstance(x,list)}
un=lambda s:s.strip('"')
refs={un(y[1]) for c in sec["components"][1:] for y in c if y[0]=="ref"}
got={}
for n in sec["nets"][1:]:
    name=[un(y[1]) for y in n if y[0]=="name"][0]
    got[frozenset(f"{un(y[1][1])}.{un(y[2][1])}" for y in n if y[0]=="node")]=name
want={frozenset(v) for v in exp["nets"].values()}|{frozenset([p]) for p in exp["nc"]}
g=set(got)
print("parts",len(refs),"expected",len(exp["refs"]),"missing",sorted(set(exp["refs"])-refs),"extra",sorted(refs-set(exp["refs"])))
print("nets",len(g),"expected",len(want),"only expected",len(want-g),"only exported",len(g-want))
for m in sorted(want-g,key=sorted)[:20]: print(" EXPECTED",sorted(m)[:10])
for m in sorted(g-want,key=sorted)[:20]: print(" EXPORTED",got[m],sorted(m)[:10])
sys.exit(0 if want==g and refs==set(exp["refs"]) else 1)
