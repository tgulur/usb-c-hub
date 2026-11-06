#!/usr/bin/env python3
"""Sole acceptance check: the netlist kicad-cli exports, compared with the canonical Sheets 1-7 database plus approved_changes.json.
Parts added on later sheets are ignored for this comparison, so a net may gain pins but may not lose or swap any.
Usage: verify_netlist.py <folder with usb-c-hub.kicad_sch> [canonical json]"""
import json,os,re,subprocess,sys,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); F=os.path.abspath(sys.argv[1])
KC="/Users/tgulur/.backplane-bend/kicad/10.99.0-bp.6/bin/kicad-cli"
CANON=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,"expected_sheets1-7.json")
exp=json.load(open(CANON))
for a in json.load(open(os.path.join(HERE,"approved_changes.json")))["changes"]:
    into=a["into"]
    if a.get("merge"):
        exp["nets"][into]=sorted(set(exp["nets"].get(into,[]))|set(exp["nets"].pop(a["merge"])))
    for pin in a.get("pins",[]):
        exp["nc"]=[x for x in exp["nc"] if x!=pin]; exp["nets"][into]=sorted(set(exp["nets"].get(into,[]))|{pin})
out=os.path.join(tempfile.gettempdir(),"usb-c-hub_exported.net")
subprocess.run([KC,"sch","export","netlist","--format","kicadsexpr","-o",out,os.path.join(F,"usb-c-hub.kicad_sch")],capture_output=True,text=True)
def parse(t):
    st=[[]]
    for k in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t):
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
tree=parse(open(out).read()); sec={x[0]:x for x in tree[1:] if isinstance(x,list)}; un=lambda s:s.strip('"')
refs={un(y[1]) for c in sec["components"][1:] for y in c if y[0]=="ref"}
canon=set(exp["refs"]); got={}
for n in sec["nets"][1:]:
    name=un([y[1] for y in n if y[0]=="name"][0])
    nodes={f"{un(y[1][1])}.{un(y[2][1])}" for y in n if y[0]=="node"}
    kept=frozenset(p for p in nodes if p.split(".")[0] in canon)
    if kept: got[kept]=name
want={frozenset(v):k for k,v in exp["nets"].items()}; want.update({frozenset([p]):None for p in exp["nc"]})
# Names: the master export is what KiCad itself called each net before the redraw
master=parse(open(os.path.join(HERE,"..","netlists","usb-c-hub_sheets1-7.net")).read())
for n in {x[0]:x for x in master[1:] if isinstance(x,list)}["nets"][1:]:
    nd=frozenset(f"{un(y[1][1])}.{un(y[2][1])}" for y in n if y[0]=="node")
    if nd in want and want[nd]: want[nd]=un([y[1] for y in n if y[0]=="name"][0])
miss=set(want)-set(got); extra=set(got)-set(want)
names=[(want[k],got[k]) for k in want if k in got and want[k] and want[k]!=got[k]]
print(f"parts: {len(canon&refs)} of {len(canon)} canonical, {len(refs-canon)} added on later sheets; missing {sorted(canon-refs)}")
print(f"nets: {len(want)-len(miss)} of {len(want)} canonical match; only canonical {len(miss)}, only exported {len(extra)}, renamed {len(names)}")
for m in sorted(miss,key=sorted)[:25]: print(" CANONICAL",want[m],sorted(m)[:10])
for m in sorted(extra,key=sorted)[:25]: print(" EXPORTED ",got[m],sorted(m)[:10])
for a,b in names[:25]: print(" RENAMED  ",a,"->",b)
sys.exit(0 if not miss and not extra and canon<=refs else 1)
