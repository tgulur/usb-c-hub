# Draws docs/block-diagram.png: signal and power architecture of the hub.
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(13, 7.6), dpi=130)
ax.set_xlim(0, 130); ax.set_ylim(0, 76); ax.axis("off")
C = dict(conn="#E8E6DF", ic="#DCE9F7", risk="#F9D9CF", pwr="#E3F1DE")

def box(x, y, w, h, t, kind="ic", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8",
                                fc=C[kind], ec="#333", lw=1))
    ax.text(x + w/2, y + h/2, t, ha="center", va="center", fontsize=fs)

def line(p, q, t="", col="#1F5FA8", lw=1.8, off=(0, 1.0), fs=7.5):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, shrinkA=0, shrinkB=0))
    if t:
        ax.text((p[0]+q[0])/2 + off[0], (p[1]+q[1])/2 + off[1], t, ha="center", fontsize=fs, color=col)

box(2, 40, 13, 14, "J1\nUSB-C input\n(host)", "conn")
box(27, 39, 19, 16, "U1 LT8711UXE1\nCC + DP alt mode\nUSB3 flip switch\nHDMI TX\n(sourcing blocked)", "risk")
box(56, 44, 16, 14, "U2 GL3523\n(QFN-76)\n4-port hub", "ic")
box(87, 12, 14, 10, "U3 GL3523\n(QFN-48)\n2-port hub", "ic")
box(83, 62, 15, 9, "U4 RTL8153B\nUSB-to-GbE", "ic")
box(83, 47, 15, 7, "U5 HD3SS3220", "ic")
box(83, 34, 15, 7, "U6 HD3SS3220", "ic")
box(56, 22, 16, 9, "U9 TPD12S016\nHDMI ESD/level", "ic")
box(114, 62, 14, 9, "J7 RJ45\nmagjack", "conn")
box(114, 47, 14, 7, "J2 USB-C out", "conn")
box(114, 34, 14, 7, "J3 USB-C out", "conn")
box(114, 21, 14, 7, "J4 USB-A out", "conn")
box(114, 8, 14, 7, "J5 USB-A out", "conn")
box(27, 22, 19, 9, "J6 HDMI", "conn")

line((15, 47), (27, 47), "SS x4 + AUX\n+ CC", off=(0, 1.2))
line((46, 51), (56, 51), "USB3", off=(0, 1))
ax.plot([8, 8, 40], [54, 57, 57], color="#7A4FB5", lw=1.8)
line((40, 57), (56, 57), col="#7A4FB5")
ax.text(32, 58, "USB 2.0 (D+/D-) bypasses U1", ha="center", fontsize=7.5, color="#7A4FB5")
line((36, 39), (56, 28), "HDMI TMDS (up to 3 Gbps/ch)", col="#B5532A", off=(10, 2.5))
line((56, 26), (46, 26), col="#B5532A")
line((72, 55), (83, 66), "P1", off=(-1.4, 1))
line((72, 51), (83, 51), "P2", off=(0, 0.8))
line((72, 47), (83, 38), "P3", off=(-1.4, -1.6))
line((68, 44), (87, 18), "P4 (cascade)", off=(8, -4))
line((98, 66), (114, 66), "1000BASE-T", off=(0, 0.8))
line((98, 51), (114, 51), "USB3 + D+/D-", off=(0, 0.8))
line((98, 38), (114, 38), "USB3 + D+/D-", off=(0, 0.8))
line((101, 19), (114, 24), "P2", off=(0, 0.8))
line((101, 15), (114, 11), "P3", off=(0, -1.8))

box(2, 2, 13, 11, "J1 VBUS\n5V only\n(no PD input)", "conn")
box(20, 2, 16, 11, "D1 TVS + FB1\n+ U10 3A switch\nsoft start", "pwr")
box(41, 2, 15, 11, "5V_SYS\nto U2 U3 U4 U5 U6\n+ port switches", "pwr", 8)
box(61, 8, 22, 5.5, "U7 3.3V, U8 1.2V\nfor U1 + HD3SS3220", "pwr", 7)
box(61, 1, 22, 5.5, "U11-U14 port switches\n(fault flag to hub)", "pwr", 7)
line((15, 7.5), (20, 7.5), col="#3B7D2F")
line((36, 7.5), (41, 7.5), col="#3B7D2F")
line((56, 10.5), (61, 10.5), col="#3B7D2F")
line((56, 4), (61, 4), col="#3B7D2F")
ax.text(2, 73, "USB-C hub: planned architecture", fontsize=13, weight="bold")
fig.savefig(sys.argv[1], bbox_inches="tight", facecolor="white")
