#!/usr/bin/env python3
"""Build duth_opamp_core (DUTh op-amp @995c706) from the r2_* PDK-generated primitives.

Emits scripts/build_core.tcl. Placement/routing derived from primitive geometry read
from the saved .mag files (see maglib.py). Layers: met1 local straps + supply rails,
met2 stubs/horizontals, met3 cross-row columns, met4 cap top plate + port pads.
Usage: python3 -I scripts/build_core.py   (run from rev2_995c706/)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maglib import read_mag, ports

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = 0.005


def q(v):
    return round(round(v / G) * G, 3)


class Dev:
    def __init__(self, name, cx, cy, flip=False, base="bottom"):
        self.name, self.flip = name, flip
        self.m = read_mag(os.path.join(R, f"r2_{name}.mag"))
        self.p = ports(self.m)
        bry = self.p["B"][0][1][1]          # ring centreline (negative, cell coords)
        # base: ring edge (bottom for normal, top for flipped) placed at given y
        self.cx = q(cx)
        self.cy = q(cy - bry) if not flip else q(cy + bry)
        dc = [r for k in ("ndiffc", "pdiffc") for r in self.m["layers"].get(k, [])]
        self.sx = sorted(set(q((r[0] + r[2]) / 2) for r in dc))
        self.dy = (min(r[1] for r in dc), max(r[3] for r in dc)) if dc else (0.0, 0.0)
        self.gy = self.p["G"][0][1][1] if "G" in self.p else None
        self.bry = bry
        b = self.m["bbox"]
        self.hw = b[2]

    def X(self, x):
        return q(self.cx + x)

    def Y(self, y):
        return q(self.cy - y if self.flip else self.cy + y)

    def strips(self):
        return [self.X(x) for x in self.sx]

    def gate_y(self):
        return self.Y(self.gy)

    def ring_y(self):
        return self.Y(self.bry)

    def sd_y(self, frac):
        """y inside the S/D contact span; frac 0=ring-side end, 1=gate-side end."""
        lo, hi = self.dy[0] + 0.2, self.dy[1] - 0.2
        if hi < lo:
            lo = hi = (self.dy[0] + self.dy[1]) / 2
        return self.Y(lo + frac * (hi - lo))


T = []          # tcl lines


def emit(s):
    T.append(s)


def rect(layer, x1, y1, x2, y2):
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2))
    emit(f"r {layer} {q(x1)} {q(y1)} {q(x2)} {q(y2)}")


def hseg(layer, x1, x2, y, w):
    rect(layer, x1, y - w / 2, x2, y + w / 2)


def vseg(layer, x, y1, y2, w):
    rect(layer, x - w / 2, y1, x + w / 2, y2)


def v1(x, y):
    emit(f"v1 {q(x)} {q(y)}")


def v2(x, y):
    emit(f"v2 {q(x)} {q(y)}")


def v3(x, y):
    emit(f"v3 {q(x)} {q(y)}")


def mc(x, y):
    emit(f"mc {q(x)} {q(y)}")


W1, W2, W3 = 0.23, 0.40, 0.40
WS = 0.30   # narrow met2 in the MS2/MS3 startup corner

# ------------------------------------------------------------------ placement
YN = 1.37          # NMOS-row ring bottom centreline
YL = 16.60         # LVT pair ring bottom
YP = 42.00         # PMOS-row ring top (devices flipped: gates face the channel)
D = {}
for n, x in [("MS3", 3.38), ("MS2", 7.64), ("R9", 11.65), ("MN2", 17.295), ("MN1", 23.19),
             ("M5", 28.54), ("M6", 40.43), ("R5", 51.20)]:
    D[n] = Dev(n, x, YN)
D["M1"] = Dev("M1", 26.04, YL)
D["M2"] = Dev("M2", 31.04, YL)
for n, x in [("MS1", 9.66), ("MP1", 17.52), ("MP2", 21.78), ("M3", 26.04), ("M4", 31.04), ("M7", 42.385)]:
    D[n] = Dev(n, x, YP, flip=True)
C1 = read_mag(os.path.join(R, "r2_C1.mag"))
C1X, C1Y = 71.10, 15.70

for n, d in D.items():
    orient = "upsidedown" if d.flip else ""
    emit(f"place r2_{n} X{n} {d.cx} {d.cy} {{{orient}}}")
emit(f"place r2_C1 XC1 {C1X} {C1Y} {{}}")

# ------------------------------------------------------------------ supplies
# Vss rail (met1) over NMOS-row ring bottoms; Vdd rail over PMOS-row ring tops.
hseg("metal1", -4.4, 53.0, YN, 0.66)
hseg("metal1", -8.4, 51.6, YP + 0.10, 0.70)
for n in ["MS3", "MS2", "R9", "MN2", "MN1", "M5", "M6", "R5"]:
    d = D[n]
    k = 0.0
    xs = []
    x = d.cx - d.hw + 0.45
    while x <= d.cx + d.hw - 0.45 + 1e-6:
        xs.append(x); x += 0.6
    for x in xs:
        mc(x, d.ring_y())
for n in ["MS1", "MP1", "MP2", "M3", "M4", "M7"]:
    d = D[n]
    x = d.cx - d.hw + 0.45
    while x <= d.cx + d.hw - 0.45 + 1e-6:
        mc(x, d.ring_y()); x += 0.6


def to_rail(d, x, rail_y, w=W1):
    """extend a S/D strip (met1) to the supply rail (straight, on the ring side)."""
    yend = d.Y(d.dy[0])
    vseg("metal1", x, rail_y, yend, w)


s = D["MS3"].strips(); to_rail(D["MS3"], s[1], YN)          # MS3 S
s = D["MS2"].strips(); to_rail(D["MS2"], s[1], YN)          # MS2 S
s = D["MN1"].strips(); to_rail(D["MN1"], s[1], YN)          # MN1 S
s = D["M5"].strips();  [to_rail(D["M5"], x, YN) for x in s[1::2]]   # M5 S1,S3
s = D["M6"].strips();  [to_rail(D["M6"], x, YN) for x in s[1::2]]   # M6 odd strips -> Vss
# R9 bottom terminal (R2) -> Vss
r9 = D["R9"]; r2y = r9.Y(r9.p["R2"][0][1][1])
rect("metal1", r9.cx - 0.25, YN, r9.cx + 0.25, r2y)
# PMOS sources -> Vdd rail
for n, idx in [("MS1", [1]), ("MP1", [1]), ("MP2", [1]), ("M3", [1]), ("M4", [1])]:
    s = D[n].strips(); [to_rail(D[n], s[i], YP) for i in idx]
s = D["M7"].strips(); [to_rail(D["M7"], x, YP) for x in s[0::2]]   # M7 even strips (8) -> Vdd
# LVT pair rings -> Vss via met1 straps to the M5 ring top
m5top = D["M5"].Y(-D["M5"].bry)
for n, x in [("M1", 26.30), ("M2", 30.78)]:
    d = D[n]
    mc(x, m5top); mc(x, d.ring_y())
    vseg("metal1", x, m5top - 0.16, d.ring_y() + 0.16, 0.29)
# power pads: met1 -> met4 stacks at rail left ends (wrapper VGND / VDPWR stripes land here)


def stack(x1, x2, y, layer_top=4):
    for xx in [x1 + 0.4 + 0.6 * i for i in range(int((x2 - x1 - 0.5) / 0.6))]:
        v1(xx, y)
        v2(xx, y)
        v3(xx, y)


def pwr_pad(xc, y):
    # interleaved via1/via2/via3 on a 2.0 x 0.8 pad; metal sheets on each layer
    for L in ("metal2", "metal3", "metal4"):
        hseg(L, xc - 1.0, xc + 1.0, y, 0.80)
    for i, xx in enumerate([xc - 0.70, xc - 0.10, xc + 0.50]):
        v1(xx, y)
    for xx in [xc - 0.40, xc + 0.20, xc + 0.75]:
        pass
    v2(xc - 0.40, y); v2(xc + 0.25, y)
    v3(xc - 0.55, y); v3(xc + 0.45, y)


pwr_pad(-3.0, YN)
pwr_pad(-7.0, YP + 0.10)

xc = [r for r in r9.m["layers"]["xpolycontact"]]
uy1 = r9.Y(min(r[1] for r in xc)) - 0.25; uy2 = r9.Y(max(r[3] for r in xc)) + 0.25
# URPM widening lives in r2_R9 itself (scripts/add_r9_urpm_hint.tcl); parent-level hints are not merged
# ------------------------------------------------------------------ net4 (bias gate line)
# met1 strap through gate pads MN2..M6, plus extension west to x=13.6
gy = D["M5"].gate_y()
hseg("metal1", 13.40, D["M6"].X(7.2), gy, 0.20)
mn1 = D["MN1"]; mds = mn1.strips()
v1(mds[0], mn1.sd_y(0.8)); v1(mn1.cx, gy)
vseg("metal2", mds[0], mn1.sd_y(0.8), gy, W2); hseg("metal2", mds[0], mn1.cx, gy, W2)
# column x=21.06 to MP2 drain
v1(21.06, gy); vseg("metal2", 21.06, gy, gy + 0.9, W2); v2(21.06, gy + 0.9)
mp2 = D["MP2"]; pds = mp2.strips(); ytop = mp2.sd_y(0.3)
v2(21.06, ytop - 0.8); vseg("metal3", 21.06, gy + 0.9, ytop - 0.8, W3)
vseg("metal2", 21.06, ytop - 0.8, ytop, W2); hseg("metal2", 21.06, pds[0], ytop, W2); v1(pds[0], ytop)
# MS2 gate: met3 down at x=13.6, met2 west at gate level of MS2
ms2 = D["MS2"]; g2 = ms2.gate_y()
v1(13.60, gy); vseg("metal2", 13.60, gy, gy + 0.9, W2); v2(13.60, gy + 0.9)
vseg("metal3", 13.60, g2, gy + 0.9, W3); v2(13.60, g2)
hseg("metal2", ms2.cx, 13.60, g2, W2); v1(ms2.cx, g2)

# ------------------------------------------------------------------ net6 (startup)
ms3 = D["MS3"]; ms1 = D["MS1"]
y6 = ms3.gate_y()
v1(ms3.cx, y6)
md = ms2.strips()[0]; yd2 = ms2.sd_y(0.5)
v1(md, yd2)
hseg("metal2", ms3.cx, 5.00, y6, WS); v2(5.00, y6)
hseg("metal2", 5.00, md, yd2, WS) if abs(yd2 - y6) < 0.05 else (hseg("metal2", 5.0, md, yd2, WS), vseg("metal2", 5.0, y6, yd2, WS))
s1 = ms1.strips(); y1d = ms1.sd_y(0.5); y1g = ms1.gate_y()
v1(s1[0], y1d); v1(ms1.cx, y1g)
vseg("metal3", 5.00, y6, y1d, W3); v2(5.00, y1d)
hseg("metal2", 5.00, s1[0], y1d, W2)
vseg("metal2", s1[0], y1g, y1d, W2); hseg("metal2", s1[0], ms1.cx, y1g, W2)

# ------------------------------------------------------------------ net7 (bias PMOS side)
mn2 = D["MN2"]; n2 = mn2.strips()
y7 = mn2.sd_y(0.75)
for x in n2[1::2]:
    v1(x, y7)
hseg("metal2", n2[1], n2[3], y7, W2)
COL7 = 16.60
v2(COL7, y7)
ys3 = ms3.sd_y(0.5); d3 = ms3.strips()[0]
v1(d3, ys3); hseg("metal2", d3 - 0.1, COL7, ys3, WS); v2(COL7, ys3)
mp1 = D["MP1"]; p1 = mp1.strips(); y7p = mp1.sd_y(0.6); g7 = mp1.gate_y()
v1(p1[0], y7p); v1(mp1.cx, g7)
v2(COL7, y7p); vseg("metal3", COL7, ys3, y7p, W3)
hseg("metal2", COL7, p1[0], y7p, W2)
vseg("metal2", p1[0], g7, y7p, W2); hseg("metal2", p1[0], mp1.cx, g7, W2)
hseg("metal1", mp1.X(0.30), mp2.X(-0.30), g7, 0.20)          # MP1/MP2 gate strap

# ------------------------------------------------------------------ net8 (beta multiplier)
y8 = mn2.sd_y(0.45)
for x in n2[0::2]:
    v1(x, y8)
r1y = r9.Y(r9.p["R1"][0][1][1])
hseg("metal2", r9.cx, n2[-1], y8, W2)
vseg("metal2", r9.cx, y8, r1y, W2); v1(r9.cx, r1y)

# ------------------------------------------------------------------ net1 (tail)
m5 = D["M5"]; s5 = m5.strips(); m1 = D["M1"]; m2 = D["M2"]
y1n = m5.sd_y(0.75)
for x in s5[0::2]:
    v1(x, y1n)
hseg("metal2", s5[0], s5[2], y1n, W2)
COL1 = 28.60
v2(COL1, y1n)
y1s = m1.sd_y(0.30)
v1(m1.strips()[1], y1s); v1(m2.strips()[1], y1s)
hseg("metal2", m1.strips()[1], m2.strips()[1], y1s, W2)
v2(COL1, y1s); vseg("metal3", COL1, y1n, y1s, W3)

# ------------------------------------------------------------------ net2 (mirror)
m3 = D["M3"]; m4 = D["M4"]
xd = m1.strips()[0]
yd1 = m1.sd_y(0.30); yd3 = m3.sd_y(0.25); gm = m3.gate_y()
v1(xd, yd1); v1(xd, yd3); v1(m3.cx, gm)
vseg("metal2", xd, yd1, yd3, W2)
hseg("metal2", xd, m3.cx, gm, W2)
hseg("metal1", m3.X(0.30), m4.X(-0.30), gm, 0.20)            # M3/M4 gate strap

# ------------------------------------------------------------------ net3 (stage-1 output)
m7 = D["M7"]; g7y = m7.gate_y()
yd2 = m2.sd_y(0.10)
v1(m2.strips()[0], yd2)
COL3 = 33.20
hseg("metal2", m2.strips()[0], COL3 + 0.2, yd2, W2); v2(COL3, yd2)
yd4 = g7y
v1(m4.strips()[0], m4.sd_y(0.0))
vseg("metal2", m4.strips()[0], m4.sd_y(0.0), yd4, W2)
v1(m7.X(-7.20), g7y)
hseg("metal2", m4.strips()[0], m7.X(-7.20), yd4, W2)
v2(COL3, yd4); vseg("metal3", COL3, yd2, yd4, W3)
# east end of the M7 gate strap -> column x=52.0 -> R5 bottom terminal (R2)
r5 = D["R5"]; r5b = r5.Y(r5.p["R2"][0][1][1]); r5t = r5.Y(r5.p["R1"][0][1][1])
COL3E = 52.10
v1(m7.X(7.20), g7y); hseg("metal2", m7.X(7.20), COL3E + 0.2, g7y, W2); v2(COL3E, g7y)
v1(r5.cx, r5b); hseg("metal2", r5.cx, COL3E + 0.2, r5b, W2); v2(COL3E, r5b)
vseg("metal3", COL3E, r5b, g7y, W3)

# ------------------------------------------------------------------ Vout
m6 = D["M6"]; s6 = m6.strips()
yo = m6.sd_y(0.45)
for x in s6[0::2]:
    v1(x, yo)
COLO = 49.60
hseg("metal2", s6[0], COLO + 0.2, yo, W2); v2(COLO, yo)
s7 = m7.strips(); yo7 = m7.sd_y(0.45)
for x in s7[1::2]:
    v1(x, yo7)
hseg("metal2", s7[1], COLO + 0.2, yo7, W2); v2(COLO, yo7)
vseg("metal3", COLO, yo, yo7, W3)
# to C1 bottom plate (met3): met2 under the net3 column, then met3 into the plate
YC = 13.00
v2(COLO, YC); hseg("metal2", COLO, 54.50, YC, W2); v2(54.30, YC)
hseg("metal3", 54.10, C1X - 14.0, YC, 0.60)

# ------------------------------------------------------------------ net5 (R5 top -> C1 top plate, met4)
v1(r5.cx, r5t); hseg("metal2", r5.cx, 53.50, r5t, W2); v2(53.30, r5t)
vseg("metal3", 53.30, r5t - 0.25, r5t + 0.85, 0.42); v3(53.30, r5t + 0.65)
hseg("metal4", 53.05, C1X - 14.5, r5t + 0.65, 0.80)

# ------------------------------------------------------------------ input/output port pads (met4)


def up_to_m4(x, y, dy=1.0):
    v1(x, y); vseg("metal2", x, y, y + dy, W2); v2(x, y + dy)
    vseg("metal3", x, y + dy, y + 2 * dy, W3); v3(x, y + 2 * dy)
    return y + 2 * dy


yin = up_to_m4(m1.cx, m1.gate_y(), 0.9)
emit(f"pad VinN {m1.cx} {q(yin)}")
yip = up_to_m4(m2.cx, m2.gate_y(), 0.9)
emit(f"pad VinP {m2.cx} {q(yip)}")
# Vout port: via3 on the Vout column, met4 east to x=53.62 (sits directly above ua[2] when the core is at x+60)
YVO = q(yo + 0.60)
v3(COLO, YVO); hseg("metal4", COLO - 0.2, 53.62, YVO, 0.80)
emit(f"pad Vout 53.62 {YVO}")
emit(f"plab Vss metal4 -3.0 {YN}")
emit(f"plab Vdd metal4 -7.0 {q(YP + 0.10)}")

HDR = r"""# GENERATED by scripts/build_core.py -- do not edit by hand
set R $::env(BUILD)/magic
set out [expr {[info exists ::env(CORE_SAVE)] ? "save" : "nosave"}]
cd $R/work
addpath $R
foreach c {C1 M1 M2 M3 M4 M5 M6 M7 MN1 MN2 MP1 MP2 MS1 MS2 MS3 R5 R9} { load $R/r2_$c }
if {[lsearch [cellname list allcells] duth_opamp_core] >= 0} { error "STOP: duth_opamp_core already in memory" }
cellname create duth_opamp_core
load duth_opamp_core
snap internal
proc um {v} { return [format %.3fum $v] }
proc r {layer x1 y1 x2 y2} { box values [um $x1] [um $y1] [um $x2] [um $y2]; paint $layer }
proc sq {x y h} { box values [um [expr {$x-$h}]] [um [expr {$y-$h}]] [um [expr {$x+$h}]] [um [expr {$y+$h}]] }
proc v1 {x y} { sq $x $y 0.13; sky130::via1_draw }
proc v2 {x y} { sq $x $y 0.14; sky130::via2_draw }
proc v3 {x y} { sq $x $y 0.16; sky130::via3_draw }
proc mc {x y} { sq $x $y 0.085; paint mcon }
proc place {cell inst x y orient} {
  select clear
  box values [um $x] [um $y] [um $x] [um $y]
  set u [getcell $cell child 0 0]
  if {$u eq ""} { error "STOP: getcell $cell failed" }
  if {$orient ne ""} { $orient }
  identify $inst
  select cell $inst
  set b [box values]
  puts [format "PLACED %s %s ctr=(%.3f,%.3f)" $inst $cell [expr {([lindex $b 0]+[lindex $b 2])*0.0025}] [expr {([lindex $b 1]+[lindex $b 3])*0.0025}]]
}
set pn 0
proc pad {name x y} {
  global pn
  r metal4 [expr {$x-0.4}] [expr {$y-0.4}] [expr {$x+0.4}] [expr {$y+0.4}]
  sq $x $y 0.2; label $name c metal4; port make [incr pn]
}
proc maskhint {layer x1 y1 x2 y2} {
  set v [list]; foreach c [list $x1 $y1 $x2 $y2] { lappend v [expr {int(round($c/0.005))}] }
  property MASKHINTS_$layer [join $v " "]
}
proc plab {name layer x y} { global pn; sq $x $y 0.2; label $name c $layer; port make [incr pn] }
"""
TAIL = r"""
select clear
# ---- checks
drc style drc(full)
select top cell
drc check; drc catchup
set n [drc list count total]
puts "DRC_TOP_TOTAL=$n"
set f [open $R/drc/duth_opamp_core_drc.txt w]
puts $f "drc(full) total=$n"
foreach {why boxes} [drc listall why] { puts $f "[llength $boxes] :: $why"; foreach b $boxes { puts $f "    $b" } }
close $f
extract all
ext2spice lvs
ext2spice -o $R/extract/duth_opamp_core.spice
if {$out ne "nosave"} {
  if {[file exists $R/duth_opamp_core.mag]} { error "STOP: duth_opamp_core.mag exists (archive it first)" }
  save $R/duth_opamp_core
  puts "SAVED duth_opamp_core"
}
quit -noprompt
"""
with open(os.path.join(R, "scripts", "build_core.tcl"), "w") as f:
    f.write(HDR + "\n".join(T) + "\n" + TAIL)
print("wrote build_core.tcl", len(T), "ops")
for n, d in D.items():
    print(f"  {n:4s} c=({d.cx},{d.cy}) flip={d.flip} strips={d.strips()} gate_y={d.gate_y() if d.gy is not None else '-'} ring_y={d.ring_y()}")
