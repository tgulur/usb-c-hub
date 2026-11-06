#!/usr/bin/env python3
"""Exports the netlist from a drawn schematic with kicad-cli and compares every net with the checked netlist.
Usage: verify_schematic.py <folder with usb-c-hub.kicad_sch>"""
import os,re,sys,subprocess,runpy,contextlib,io,collections
HERE=os.path.dirname(os.path.abspath(__file__)); F=sys.argv[1]
KC="/Users/tgulur/.backplane-bend/kicad/10.99.0-bp.6/bin/kicad-cli"
with contextlib.redirect_stdout(io.StringIO()):
    NL=runpy.run_path(os.path.join(HERE,"..","netlists","gen_netlist.py"))
out=os.path.join(F,"exported.net")
r=subprocess.run([KC,"sch","export","netlist","--format","kicadsexpr","-o",out,os.path.join(F,"usb-c-hub.kicad_sch")],capture_output=True,text=True)
if not os.path.exists(out): print(r.stdout,r.stderr); sys.exit(2)
tree=NL["parse"](open(out).read())
sec={x[0]:x for x in tree[1:] if isinstance(x,list)}
un=lambda s:s.strip('"')
got={}; refs=set()
for comp in sec["components"][1:]:
    ref=[un(y[1]) for y in comp if y[0]=="ref"][0]
    refs.add(ref)
gotnames={}
for n in sec["nets"][1:]:
    name=[un(y[1]) for y in n if y[0]=="name"][0]
    nodes=frozenset((un(y[1][1]),un(y[2][1])) for y in n if y[0]=="node")
    gotnames[nodes]=name
exp=set(frozenset((r,p) for r,p,_,_ in v) for v in NL["nets"].values())
exp|=set(frozenset([(c["ref"],p)]) for c,p,_ in NL["ncs"])
want_refs={c["ref"] for c in NL["comps"]}
print("parts in schematic",len(refs),"expected",len(want_refs),"missing",sorted(want_refs-refs),"extra",sorted(refs-want_refs))
got=set(k for k in gotnames if k)
# Expected singleton nets that come from off-sheet labels stay singletons
miss=exp-got; extra=got-exp
print("nets exported",len(got),"expected",len(exp),"only expected",len(miss),"only exported",len(extra))
for m in sorted(miss,key=lambda s:sorted(s))[:30]: print(" EXPECTED",sorted(m)[:10])
for m in sorted(extra,key=lambda s:sorted(s))[:30]: print(" EXPORTED",gotnames[m],sorted(m)[:10])
sys.exit(0 if not miss and not extra and refs==want_refs else 1)
