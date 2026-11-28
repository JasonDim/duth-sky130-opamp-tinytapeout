# Wrapper tt_um_duth_opamp for Tiny Tapeout tt_analog_1x2 (adapted from tt-support-tools
# tech/sky130A/def/analog/magic_init_project.tcl @7d2d2ef5; original kept in ../def/).
# Pin map (user approved 2026-11-24): ua[0]=VinP ua[1]=VinN ua[2]=Vout VDPWR=Vdd VGND=Vss.
# Unused uo_out/uio_out/uio_oe tied to VGND. ua[3..7] left unconnected (rev3).
set M $::env(BUILD)/magic
set TOP tt_um_duth_opamp
cd $M
if {[file exists $M/$TOP.mag]} { error "STOP: $TOP.mag exists" }
def read ../def/tt_analog_1x2.def
cellname rename tt_um_template $TOP
load $TOP
snap internal
proc um {v} { return [format %.3fum $v] }
proc r {layer x1 y1 x2 y2} { box values [um $x1] [um $y1] [um $x2] [um $y2]; paint $layer }
proc sq {x y h} { box values [um [expr {$x-$h}]] [um [expr {$y-$h}]] [um [expr {$x+$h}]] [um [expr {$y+$h}]] }
proc v3 {x y} { sq $x $y 0.16; sky130::via3_draw }

# ---- core instance (origin at OX,OY)
set OX 60.0; set OY 12.0
box values [um $OX] [um $OY] [um $OX] [um $OY]
set u [getcell duth_opamp_core child 0 0]
if {$u eq ""} { error "STOP: getcell failed" }
identify Xcore

# ---- power stripes: met4, 2um wide, y 5 .. 218 (>= top-10um), over the core power pads
proc draw_power_stripe {name x1 x2} {
    box values [um $x1] 5um [um $x2] 218um
    paint met4
    label $name FreeSans 0.25u -met4
    port make
    port use [expr {$name eq "VGND" ? "ground" : "power"}]
    port class bidirectional
    port connections n s e w
}
draw_power_stripe VDPWR [expr {$OX-8.0}] [expr {$OX-6.0}]
draw_power_stripe VGND  [expr {$OX-4.0}] [expr {$OX-2.0}]

# ---- analog signals: met4 verticals, met3 horizontals below the core
proc route {xs ys xp yh} {
  # xs,ys: core pad (met4); xp: pin centre; yh: horizontal level
  r metal4 [expr {$xs-0.4}] $yh [expr {$xs+0.4}] $ys
  v3 $xs $yh
  r metal3 [expr {min($xs,$xp)-0.3}] [expr {$yh-0.3}] [expr {max($xs,$xp)+0.3}] [expr {$yh+0.3}]
  v3 $xp $yh
  r metal4 [expr {$xp-0.45}] 0 [expr {$xp+0.45}] [expr {$yh+0.3}]
}
# VinN core pad (26.04, PADY), VinP (31.04, PADY), Vout (53.62, VOUTY): passed in by the runner
set PADY  [expr {$OY + $::env(PADY)}]
set VOUTY [expr {$OY + $::env(VOUTY)}]
route [expr {$OX+26.04}] $PADY 132.94 6.5      ;# VinN -> ua[1]
route [expr {$OX+31.04}] $PADY 152.26 9.0      ;# VinP -> ua[0]
r metal4 [expr {113.62-0.45}] 0 [expr {113.62+0.45}] $VOUTY   ;# Vout -> ua[2] (straight drop)

# rev3 (approved 2026-11-24): unused ua[3..7] carry NO metal (TT precheck analog_pin_check requires this)

# ---- unused digital outputs -> VGND (met3 bus y=219.5, met4 stubs from each pin)
set outs {}
foreach b {uo_out uio_out uio_oe} { for {set i 0} {$i < 8} {incr i} { lappend outs "$b\[$i\]" } }
set xs {94.30 91.54 88.78 86.02 83.26 80.50 77.74 74.98
        72.22 69.46 66.70 63.94 61.18 58.42 55.66 52.90
        50.14 47.38 44.62 41.86 39.10 36.34 33.58 30.82}
r metal3 30.4 219.2 94.7 219.8
foreach x $xs { r metal4 [expr {$x-0.2}] 219.2 [expr {$x+0.2}] 225.76; v3 $x 219.5 }
# VGND stripe -> bus: narrow met4 riser (keeps >=0.3um from the uio_out[5]/[6] stubs)
r metal4 [expr {$OX-3.6}] 218.0 [expr {$OX-2.4}] 219.8
v3 [expr {$OX-3.0}] 219.5

select clear
drc style drc(full)
select top cell; expand
drc check; drc catchup
set n [drc list count total]
puts "DRC_WRAPPER_TOTAL=$n"
set f [open $M/../drc_wrapper.txt w]
puts $f "drc(full) total=$n"
foreach {why boxes} [drc listall why] { puts $f "[llength $boxes] :: $why"; foreach b $boxes { puts $f "    $b" } }
close $f
save $M/$TOP
puts "SAVED $TOP"
quit -noprompt
