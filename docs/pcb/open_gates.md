# Open gates

Nothing here is closed by DRC. No release for fabrication.

| Gate | State | Closes by |
|---|---|---|
| 5 A limit margin | Open, 0.2 A at 4.8 A ports | Bench, or a design change |
| Startup from a 3 A source into 2640 uF | Open | Bench, or added parts |
| FRS dip at connector, full load | Open, predicted below 4.75 V | Bench; not validated |
| Longer sink-path intervals | Unproven | Bench |
| Full VBUS and return drop | Plane and switch estimated; output copper unrouted | Routed-path calculation, then bench |
| Thermal: R301, SW2 neck, pin 11 stub, switches | Estimates only | Thermal camera at full load |
| Buck-node and gate ringing | Not measured | Probe on prototype |
| Current-sense accuracy | Not measured | Calibrate INA180 and U10 sense |
| C325 effective capacitance at 20 V | Not verified; the maker's page failed to load | Maker's DC-bias data |
| Decouplers by device pin and routed return | Not started | Audit as each block routes |
| ESD by exposed path | Worst pin 9.0 mm by straight line | Review as each connector routes |
| Skew of `USB3_A1_RX` | 1.62 mm in CAD, open | Hub maker's budget, see report |
| Lane reversals, see `pair_order_audit.txt` | 13 plus 2 TX by hand | Lane by lane |
| Impedance from the fab's calculator | Not run | Calculator, then update rules |
| Fab and assembly review | Not started | `fab_questions.md` |
| 977 ERC library warnings; 12 ignored DRC checks | Open | Restore libraries; silkscreen pass; disposition each |
| 2 isolated L3 rails, 1,076 missing links | Open | Routing |
| J7/H3 and plug access | Provisional; no enclosure exists | Real plug; enclosure design if one is made |
