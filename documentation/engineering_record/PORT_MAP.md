# Tiny Tapeout port map (user-approved 2026-11-24)

Template: `tt_analog_1x2.def` from tt-support-tools `7d2d2ef5` (unmodified). Top module: `tt_um_duth_opamp` (placeholder name; it must be unique on the shuttle).

| TT pin | Core net | Route |
|---|---|---|
| ua[0] (x 152.26) | VinP (M2 gate, non-inverting) | met4 drop at x=91.04 → met3 at y=9.0 → met4 to the pin |
| ua[1] (x 132.94) | VinN (M1 gate, inverting) | met4 drop at x=86.04 → met3 at y=6.5 → met4 to the pin |
| ua[2] (x 113.62) | Vout | straight met4 drop at x=113.62 |
| VDPWR | Vdd (1.8 V) | met4 stripe x 52–54, y 5–218, on the core Vdd via stack |
| VGND | Vss | met4 stripe x 56–58, y 5–218, on the core Vss via stack |

## Tie-offs
- **uo_out[7:0], uio_out[7:0], uio_oe[7:0] → VGND.** Each pin has a met4 stub and via3 to a met3 bus at y=219.5, which connects to the VGND stripe by a met4 riser. The spec says verbatim: "Connect any unused `uo_out`, `uio_out` and `uio_oe` pins to GND."
- **ua[7:3] → VGND.** Each pin has a met4 stub and via3 to a met3 bus at y=3.0, connected to the VGND stripe extended down to y=2.7. The spec says verbatim: "If you end up with pins which are not being driven and are floating, please either connect them to GND or use conb cells." These pins are not bonded, because "the remaining pins will not be connected". **Revert this if you prefer to leave them floating.**
- **ui_in, uio_in, clk, ena, rst_n:** left unconnected (inputs). This adds no loads.

## LVS
- Magic merges the 29 tied ports into VGND. It reports 29 "electrically shorted" warnings, all with VGND; none involve VDPWR or ua[0..2].
- The wrapper reference is `tt_submission/lvs/tt_um_duth_opamp_ref.spice`.
- 3 analog pins cost about 40+40+100 € on top of the 140 € 1x2 tile, according to the spec page. **Nothing has been purchased.**
