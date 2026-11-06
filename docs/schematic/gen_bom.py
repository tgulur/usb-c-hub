#!/usr/bin/env python3
"""Regenerates docs/bom.csv from KiCad's exported netlist, so the BOM always matches the schematic. Stock and price come from
PRICES below; a blank means not looked up. Usage: gen_bom.py <exported .net>"""
import csv,os,re,sys,collections
HERE=os.path.dirname(os.path.abspath(__file__)); OUTF=os.path.join(HERE,"..","bom.csv")
def parse(t):
    st=[[]]
    for k in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+',t):
        if k=="(": st.append([])
        elif k==")": x=st.pop(); st[-1].append(x)
        else: st[-1].append(k)
    return st[0][0]
un=lambda s:s.strip('"')
tree=parse(open(sys.argv[1]).read()); sec={x[0]:x for x in tree[1:] if isinstance(x,list)}
PRICES=dict(csv.reader(open(os.path.join(HERE,"bom_prices.csv")))) if False else {}
for r in csv.DictReader(open(os.path.join(HERE,"bom_prices.csv"))): PRICES[r["mpn"]]=r
G=collections.defaultdict(list); dnp=collections.defaultdict(list)
for c in sec["components"][1:]:
    ref=un([y[1] for y in c if y[0]=="ref"][0]); f={}
    for y in c:
        if y[0]=="fields":
            for z in y[1:]: f[un(z[1][1])]=un(z[2]) if len(z)>2 else ""
        if y[0]=="property" and un(y[1][1])=="dnp": f["DNP"]="1"
        if y[0]=="footprint": f["Footprint"]=un(y[1])
        if y[0]=="description": f["Description"]=f.get("Description") or un(y[1])
    k=(f.get("MPN",""),f.get("Manufacturer",""),f.get("LCSC",""),f.get("Footprint","").split(":")[-1])
    (dnp if f.get("DNP") else G)[k].append((ref,f.get("Description","")))
def key(r): m=re.match(r"([A-Za-z#]+)(\d+)",r); return (m.group(1),int(m.group(2)))
rows=[];total=0;unpriced=0
def emit(g,status):
    global total,unpriced
    for k,v in sorted(g.items(),key=lambda e:key(sorted(x[0] for x in e[1])[0])):
        refs=sorted((x[0] for x in v),key=key); mpn,mfr,fab,pkg=k; p=PRICES.get(mpn,{})
        price=p.get("usd",""); qty=len(refs) if status!="DNP" else 0
        st=status or p.get("status","") or "OK"
        if status!="DNP" and fab not in("Owner-supplied","none"):
            if price: total+=float(price)*qty
            else: unpriced+=1
        rows.append([" ".join(refs),qty,min(v,key=lambda x:key(x[0]))[1],mpn,mfr,fab,pkg,p.get("stock",""),price,st,p.get("note","")])
emit(G,None); emit(dnp,"DNP")
with open(OUTF,"w",newline="") as f:
    w=csv.writer(f); w.writerow(["Refs","Qty","Part","MPN","Manufacturer","Fab part","Footprint","Fab stock","Unit USD","Status","Notes"]); w.writerows(rows)
print(f"{len(rows)} lines, {sum(r[1] for r in rows)} fitted parts; priced total ${total:.2f}; {unpriced} fitted lines without a price")
print("no price:",[r[3] for r in rows if r[1] and not r[8] and r[5] not in("Owner-supplied","none")])
