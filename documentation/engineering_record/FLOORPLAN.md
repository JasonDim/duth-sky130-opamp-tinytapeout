# Floorplan and fit evidence (measured from the exported GDS)

- **Tile:** tt_analog_1x2, 161.00 × 225.76 µm = 36,347 µm². The prBoundary 235/4 is exactly (0,0)–(161,225.76).
- **Core `duth_opamp_core`:** bbox (-8.40, 0.50)–(87.18, 42.50), 95.58 × 42.00 µm = **4,014 µm², 11.0 % of the tile**. It is placed at (60, 12).
- **Result: 1x2 fits with large margin; 2x2 is not needed.** No device was resized.

## Core arrangement (core coordinates, µm)
| Row | y | Devices (left → right) |
|---|---|---|
| NMOS | ring bottoms at 1.37 on the met1 Vss rail | MS3, MS2, R9, MN2 (nf4), MN1, M5 (nf3), M6 (nf13), R5 |
| LVT pair | centres at 19.63 | M1 at x=26.04, M2 at x=31.04, symmetric about the M5 tail (x=28.54) |
| PMOS (flipped, gates face the channel) | ring tops at 42.0 on the met1 Vdd rail | MS1, MP1, MP2, M3 (above M1), M4 (above M2), M7 (nf14, above M6) |
| C1 | centre at (71.1, 15.7) | 30×30 MiM, right of the NMOS row. Top plate reached on met4 from R5; bottom plate (met3) reached from the Vout column |

## Routing layers
- **met1:** S/D strips, gate straps (MN2…M6 net4, M3/M4 net2, MP1/MP2 net7), the supply rails, and the LVT-ring Vss straps.
- **met2:** stubs and horizontals.
- **met3:** cross-row columns (net1 at x=28.6, net3 at x=33.2 and x=52.1, net4 at x=21.06 and x=13.6, net6 at x=5.0, net7 at x=16.6, Vout at x=49.6).
- **met4:** C1 top plate, net5, port pads, the wrapper stripes and analog routes.
- met5 is not used.

## Known layout limitations (not errors)
- There are no dummy devices or common-centroid interdigitation. M1/M2 and M3/M4 are only translationally symmetric. Dummies would add LVS devices.
- Inputs VinN/VinP run vertically on met4 over the core, through the stage-1 area.
- Parasitic extraction and post-layout simulation have not been run.
