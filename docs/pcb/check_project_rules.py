#!/usr/bin/env python3
"""Checks a .kicad_pro holds the approved rules, net classes, patterns and ignored checks that gen_project.py writes.
Usage: check_project_rules.py <project.kicad_pro>; exit 1 on any difference."""
import json,os,subprocess,sys,tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
f=tempfile.NamedTemporaryFile("w",suffix=".kicad_pro",delete=False); f.write("{}"); f.close()
subprocess.run([sys.executable,os.path.join(HERE,"gen_project.py"),f.name],check=True,capture_output=True)
want=json.load(open(f.name)); os.unlink(f.name); have=json.load(open(sys.argv[1])); bad=[]
wd,hd=want["board"]["design_settings"],have.get("board",{}).get("design_settings") or {}
for k,v in wd["rules"].items():
    if (hd.get("rules") or {}).get(k)!=v: bad.append(f"rule {k}: {(hd.get('rules') or {}).get(k)} != {v}")
for k,v in wd["rule_severities"].items():
    if (hd.get("rule_severities") or {}).get(k)!=v: bad.append(f"severity {k}: {(hd.get('rule_severities') or {}).get(k)} != {v}")
hc={c["name"]:c for c in have.get("net_settings",{}).get("classes",[])}
for c in want["net_settings"]["classes"]:
    h=hc.get(c["name"])
    if not h: bad.append("missing class "+c["name"]); continue
    for k in ("clearance","track_width","via_diameter","via_drill","diff_pair_width","diff_pair_gap"):
        if h.get(k)!=c.get(k): bad.append(f"class {c['name']} {k}: {h.get(k)} != {c.get(k)}")
hp={(p["netclass"],p["pattern"]) for p in have.get("net_settings",{}).get("netclass_patterns") or []}
for p in want["net_settings"]["netclass_patterns"]:
    if (p["netclass"],p["pattern"]) not in hp: bad.append("missing pattern "+p["pattern"])
print(f"rules {len(wd['rules'])}, severities {len(wd['rule_severities'])}, classes {len(want['net_settings']['classes'])}, patterns {len(want['net_settings']['netclass_patterns'])}: {len(bad)} differences")
for b in bad: print(" ",b)
sys.exit(1 if bad else 0)
