#!/usr/bin/env python3
"""Every symbol must keep the same pin numbers with the same names as the reference library folder.
Usage: verify_symbols.py <reference lib folder>"""
import os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); NEW=os.path.join(HERE,"..","..","lib"); OLD=sys.argv[1]
def read(p):
    t=open(p).read(); out={}
    for m in re.finditer(r'\n  \(symbol "([^"]+)"',t):
        j=t.find('\n  (symbol "',m.end()); b=t[m.start():j if j>0 else None]; d={}
        for nm,num in re.findall(r'\(name "([^"]*)".*?\(number "([^"]*)"',b):
            for n in num.strip("[]").split(","): d[n]=nm
        out[m.group(1)]=d
    return out
bad=0;count=0
for f in sorted(os.listdir(OLD)):
    if not f.endswith(".kicad_sym"): continue
    a,b=read(os.path.join(OLD,f)),read(os.path.join(NEW,f))
    for name in a:
        count+=1
        if a[name]!=b.get(name): bad+=1; print("DIFF",f,name,{k:(a[name].get(k),b.get(name,{}).get(k)) for k in set(a[name])|set(b.get(name,{})) if a[name].get(k)!=b.get(name,{}).get(k)})
print(f"{count} symbols compared, {bad} changed")
sys.exit(1 if bad else 0)
