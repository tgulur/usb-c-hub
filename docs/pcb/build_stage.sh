#!/bin/zsh
# Rebuilds the board in a staging folder from the schematic and runs every acceptance check there.
# The canonical board changes only with --promote, and only if the project rules check passes.
R=${0:A:h:h:h}; KC=${KC:-/Users/tgulur/.backplane-bend/kicad/10.99.0-bp.6/bin/kicad-cli}; S=${STAGE:-/tmp/stage}; P=$R/docs/pcb
python3 $P/check_project_rules.py $R/usb-c-hub.kicad_pro || exit 2
mkdir -p $S; cp $R/*.kicad_sch $R/usb-c-hub.kicad_pro $R/usb-c-hub.kicad_dru $R/sym-lib-table $R/fp-lib-table $S/; rm -rf $S/lib; cp -R $R/lib $S/lib
"$KC" sch export netlist --format kicadsexpr -o $S/x.net $S/usb-c-hub.kicad_sch 2>&1 | grep -iE '^error'
python3 - $S/x.net <<'PY'
import re,sys;t=open(sys.argv[1]).read();print("netlist parts",len(re.findall(r'\(comp\s+\(ref',t)),"nets",len(re.findall(r'\(net\s+\(code',t)))
PY
python3 $P/gen_board.py $S/x.net $S/usb-c-hub.kicad_pcb 2>&1 | tail -1 | cut -c1-80
"$KC" pcb upgrade $S/usb-c-hub.kicad_pcb 2>&1 | grep -iE 'error'
"$KC" sch erc --format json --severity-error --severity-warning -o $S/erc.json $S/usb-c-hub.kicad_sch 2>&1 | grep -iE '^error'
"$KC" pcb drc --refill-zones --save-board --format json --schematic-parity --severity-error --severity-warning --all-track-errors -o $S/drc.json $S/usb-c-hub.kicad_pcb 2>&1 | grep -E 'parity|^Error'
python3 - $S <<'PY'
import json,collections,sys
d=json.load(open(sys.argv[1]+'/drc.json')); e=json.load(open(sys.argv[1]+'/erc.json'))
print('ERC',collections.Counter((v['severity'],v['type']) for s in e['sheets'] for v in s['violations']))
print('DRC',collections.Counter((v['severity'],v['type']) for v in d['violations']),'parity',len(d['schematic_parity']),'ignored',len(d['ignored_checks']),'KiCad unconnected list',len(d['unconnected_items']))
for v in d['violations']:
    if v['severity']=='error' or v['type']=='isolated_copper': print(' ',v['type'],[i['description'][:48] for i in v['items']][:2],[(round(i['pos']['x']-50,2),round(i['pos']['y']-50,2)) for i in v['items']][:2])
PY
python3 $P/connectivity.py $S/usb-c-hub.kicad_pcb --stage | cut -c1-200
python3 $P/compare_boards.py $R/usb-c-hub.kicad_pcb $S/usb-c-hub.kicad_pcb | cut -c1-150 | head -${SHOWDIFF:-60}
if [[ "$1" == "--promote" ]]; then cp $S/usb-c-hub.kicad_pcb $R/usb-c-hub.kicad_pcb; cp $S/drc.json $R/build/drc_stage_u10.json; cp $S/erc.json $R/build/erc_stage_u10.json; python3 $P/check_project_rules.py $R/usb-c-hub.kicad_pro; echo promoted; fi
