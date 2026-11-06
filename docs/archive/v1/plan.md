# USB-C hub: design plan

Superseded by ../../plan.md (10 Gbps, 100W pass-through). Kept for history.

## What it does

| Port | Delivers | Implemented by |
|---|---|---|
| USB-C input | Data, video and all power from the host | J1 |
| USB-C out x2 | USB 3.1 Gen1 (5 Gbps), 5V | Hub + HD3SS3220 mux with CC logic |
| USB-A out x2 | USB 3.1 Gen1 (5 Gbps), 5V | Second hub |
| HDMI | 4K at 30 Hz, with USB 3 running | DP alt mode bridge |
| Ethernet | 10/100/1000 through a magjack | RTL8153B on a hub port |

![Block diagram](block-diagram.png)

## Three facts that shape the design

**1. Video and USB 3 share four high-speed lanes on the input.** Running USB 3 leaves two lanes for DisplayPort.

| Mode | Payload | Result |
|---|---|---|
| 2 lanes at 5.4 Gbps (DP 1.2) + USB 3 | 8.64 Gbps | 4K30 fits (needs about 6.3); 4K60 does not |
| 2 lanes at 8.1 Gbps (DP 1.4) + USB 3 | 12.96 Gbps | 4K60 just fits (needs about 12.8), only if the host supports DP 1.4 |
| 4 lanes, no USB 3 | 17.28 Gbps | 4K60 fits, but every port drops to USB 2 and Ethernet loses most of its gigabit speed |

Bandwidth figures are my calculation from the DP line rates, assuming 8-bit colour.

**2. Five downstream devices need two hub chips.** USB-C x2, USB-A x2 and Ethernet make five, and the GL3523 has four ports. The plan cascades a 2-port GL3523 for the USB-A ports. All ports share one 5 Gbps uplink. A single 6-port USB7206C would avoid the cascade, but it costs about 2.6 times as much as the two hubs combined ($12.61 vs $4.82), and the fab has only 70.

**3. Everything runs from the host's power.** There is no power input in the requested port list, so this estimate sets what the outputs can supply:

| Load | Power | Source |
|---|---|---|
| GL3523, 4 SS ports active | 0.83 W | Datasheet table |
| GL3523, 2 SS ports active | 0.56 W | Datasheet table |
| RTL8153B at gigabit | 0.55 W | Datasheet currents, assuming 85% regulator efficiency |
| Video bridge | about 1 W | **Assumption**: no figure is published |
| **Total** | **about 2.9 W (0.6 A at 5V)** | |

| Host offers | Left for all four output ports |
|---|---|
| 5V 900 mA | 0.3 A |
| 5V 1.5 A | 0.9 A |
| 5V 3 A | 2.4 A |

So this hub powers flash drives and mice, but it will not charge a phone quickly and it will not charge the laptop.

## Main risk: the video bridge

Nothing below is both in the fab's stock and fully documented in public. **Everything else in the BOM is in stock.**

| Option | Link | Mode with USB 3 | Built-in USB 3 switch | Public documents | Fab stock |
|---|---|---|---|---|---|
| **LT8711UXE1 (recommended)** | DP 1.2 | 4K30 | Yes | Product brief only, no pinout | 0 (listed at $4.26, minimum 3) |
| LT8711UXD + TUSB1046 | DP 1.4 | 4K60 | No (brief lists none) | Draft brief only | Bridge 0; TUSB1046 17-37, and it forces Standard assembly |
| CS5266AN + external mux | DP 1.4 at 5.4 Gbps | 4K30 | Not stated; lanes 2 and 3 are unconnected | 14-page datasheet with pinout | 0 |
| LT8711UXC | DP 1.4 | No USB 3 at all (4 lanes) | No | Datasheet with pinout | 0 |

I recommend the UXE1 because it is the one chip that handles CC, plug flip, the USB 3 path and HDMI, which removes the crosspoint switch and its control problem. The catch is that its pinout is not public, so that schematic sheet **cannot be drawn until the vendor supplies a datasheet**.

Checked and rejected: MS9282 is listed under bridges, but it converts VGA to HDMI, not DP. The fab's other in-stock bridge listings did not look relevant by their listed specs, and I did not read their datasheets.

**Questions for the vendor or an agent, before any layout:**
1. The full datasheet and reference schematic.
2. Do parts ship with firmware that does 2-lane DP + USB 3 and acts as a sink only (no PD charging)? If firmware must be loaded, what tool and interface does it need?
3. Real power at 4K30, and where to buy small quantities.

**Fallback if the UXE1 cannot be sourced:** switch to CS5266AN and an external mux, or drop to USB 2 with LT8711UXC. Both need replanning.

## Plan

| # | Phase | Output | Done when |
|---|---|---|---|
| 0 | Decisions and sourcing | Answers below; bridge datasheet and parts in hand | Bridge pinout and firmware route are confirmed |
| 1 | Schematic | 8 sheets: power, input + bridge, hub 1, hub 2, Ethernet, USB-C out, USB-A out, HDMI; MPN and fab part number on every symbol | ERC clean; every placeholder in the BOM resolved |
| 2 | Review | Design review against datasheets | Every power pin, strap and port map checked |
| 3 | Placement and stackup | 4-layer stackup with impedance control; connectors placed first | Enclosure fit checked; high-speed paths short and untangled |
| 4 | Routing | Length-matched pairs, DRC clean | DRC clean against the fab's limits; `fab.json` written with measured sizes |
| 5 | Order | Press Buy it once the fab file is ready | Exact quote confirmed; bridge supply settled |
| 6 | Bring-up | Staged test (below) | All ports pass with real devices |

**Bring-up order:** power rails with no load, then USB 2 through hub 1 (this path does not need the bridge), Ethernet, USB-C and USB-A at 5 Gbps, then video. Then try both plug orientations on every USB-C port, and a host with low current on the input.

## Board targets (estimates until placement)

- **Size:** about 95 x 50 mm. The five output connectors need about 90 mm of edge, and the input sits on the opposite side.
- **Height:** 13.5 mm for the RJ45, plus the board.
- **Stackup:** 4 layers (signal, ground, power, signal), impedance controlled, at the fab's standard 0.3 mm via.
- **Impedance:** 90 ohm differential for USB, 100 ohm for DP and HDMI.
- **Routing rules:** no common-mode chokes on USB 3; ESD parts right at the connector; keep each SuperSpeed path short with few layer changes; D+/D- matched within 1.27 mm.
- **Assembly:** mostly one side. The RJ45 is through-hole.

## Other open items

- **MAC address:** the RTL8153B has one-time memory. Confirm whether parts ship with a MAC or need Realtek's programming tool.
- **Hub setup:** GL3523 port settings (such as marking on-board ports non-removable) depend on Genesys's firmware tool and design guide, which are not public.
- **Reference schematics:** I found no open design combining these chips; see [reference-schematics.md](reference-schematics.md).
- **Compliance:** this plan targets working hardware, not USB-IF or HDMI certification.
