#!/usr/bin/env python3
"""Writes board rules and net classes into a .kicad_pro. Widths are for the 0.0994 mm L1-L2 prepreg in gen_board.py.
Usage: gen_project.py <project.kicad_pro>"""
import json,sys
mil=lambda v:round(v*0.0254,4)
def nc(name,tw,clr,dw=None,dg=None,via=(0.45,0.3),prio=1):
    d=dict(name=name,priority=prio,clearance=clr,track_width=tw,via_diameter=via[0],via_drill=via[1],microvia_diameter=0.3,microvia_drill=0.1,wire_width=6,bus_width=12,line_style=0,schematic_color="rgba(0, 0, 0, 0.000)",pcb_color="rgba(0, 0, 0, 0.000)")
    if dw: d.update(diff_pair_width=dw,diff_pair_gap=dg,diff_pair_via_gap=0.25)
    else: d.update(diff_pair_width=0.2,diff_pair_gap=0.2,diff_pair_via_gap=0.25)
    return d
classes=[nc("Default",0.15,0.127,prio=2147483647),
 nc("USB_SS_90",mil(6),mil(5),mil(6),mil(6.5)),
 nc("DP_HDMI_ETH_100",mil(5),mil(5),mil(5),mil(8.5)),
 nc("PWR_5A",mil(80),0.127,via=(0.8,0.4))]
pat=[]
for p in (r"/USB3_.*",r"/USB2_.*",r"/usb_hub/U7_TX\d_[PN]",r"/upstream_port/J1_(TX|RX)\d_[PN]",r"/upstream_port/U13_(TX|SSTX|SSRX)\d?_[PN]",r"/usb_c_out/C\d_(TX|RX)\d_[PN]",r"/ethernet/U8_TX_[PN]"): pat.append(dict(netclass="USB_SS_90",pattern=p))
for p in (r"/DP_LANE\d_[PN]",r"/upstream_port/U13_DP\d_[PN]",r"/DP_AUX_[PN]",r"/U13_AUX_[PN]",r"/TMDS_.*",r"/ethernet/U8_MDI\d_[PN]"): pat.append(dict(netclass="DP_HDMI_ETH_100",pattern=p))
for p in (r"/VBUS_CHG",r"/power_input/VBUS_CHG_F",r"/power_input/LM_DRAIN",r"V_HV",r"/VBUS_HOST",r"5V_PORT",r"/power_rails/PORT_RAW",r"/power_rails/BB_SW[12]",r"/pd_controller/[HC]_DRAIN[12]"): pat.append(dict(netclass="PWR_5A",pattern=p))
rules=dict(min_clearance=0.09,min_track_width=0.09,min_via_diameter=0.25,min_via_annular_width=0.05,min_through_hole_diameter=0.15,min_hole_clearance=0.2,min_hole_to_hole=0.25,min_copper_edge_clearance=0.3,min_silk_clearance=0,min_text_height=0.6,min_text_thickness=0.08,use_height_for_length_calcs=True,allow_blind_buried_vias=False,allow_microvias=False,min_microvia_diameter=0.2,min_microvia_drill=0.1,solder_mask_clearance=0.0,solder_mask_min_width=0.0,solder_mask_to_copper_clearance=0.0)
sev=dict(lib_footprint_issues="ignore",lib_footprint_mismatch="ignore",silk_overlap="ignore",silk_over_copper="ignore",silk_edge_clearance="ignore",text_height="ignore",text_thickness="ignore",unconnected_items="warning")
pro=json.load(open(sys.argv[1])) if open(sys.argv[1]).read().strip() else {}
pro.setdefault("board",{}).setdefault("design_settings",{})
pro["board"]["design_settings"].update(rules=rules,rule_severities=sev,defaults=dict(board_outline_line_width=0.05,copper_line_width=0.2,copper_text_size_h=1.5,copper_text_size_v=1.5,copper_text_thickness=0.3,silk_line_width=0.15,silk_text_size_h=0.8,silk_text_size_v=0.8,silk_text_thickness=0.12),diff_pair_dimensions=[dict(width=0,gap=0,via_gap=0),dict(width=mil(6),gap=mil(6.5),via_gap=0.25),dict(width=mil(5),gap=mil(8.5),via_gap=0.25)],track_widths=[0.0,mil(5),mil(6),0.25,0.5,1.0,mil(80)],via_dimensions=[dict(diameter=0,drill=0),dict(diameter=0.45,drill=0.3),dict(diameter=0.8,drill=0.4)])
pro["net_settings"]=dict(classes=classes,meta=dict(version=4),net_colors=None,netclass_assignments=None,netclass_patterns=pat)
pro.setdefault("meta",dict(filename="usb-c-hub.kicad_pro",version=3))
json.dump(pro,open(sys.argv[1],"w"),indent=2)
print(len(classes),"classes",len(pat),"patterns")
