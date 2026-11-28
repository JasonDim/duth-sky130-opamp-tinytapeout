# B2: generate all core primitives with the PDK generators; rename to r2_<inst>; save only new files.
set R $::env(BUILD)/magic
cd $R
set devs {
 XM1  sky130_fd_pr__nfet_01v8_lvt {w 4.8 l 0.8 nf 1}
 XM2  sky130_fd_pr__nfet_01v8_lvt {w 4.8 l 0.8 nf 1}
 XM3  sky130_fd_pr__pfet_01v8 {w 11.2 l 0.8 nf 1}
 XM4  sky130_fd_pr__pfet_01v8 {w 11.2 l 0.8 nf 1}
 XM5  sky130_fd_pr__nfet_01v8 {w 8 l 0.8 nf 3}
 XM6  sky130_fd_pr__nfet_01v8 {w 8 l 0.8 nf 13}
 XM7  sky130_fd_pr__pfet_01v8 {w 7.43 l 0.8 nf 14}
 XMN1 sky130_fd_pr__nfet_01v8 {w 8 l 0.8 nf 1}
 XMN2 sky130_fd_pr__nfet_01v8 {w 8 l 0.8 nf 4}
 XMP1 sky130_fd_pr__pfet_01v8 {w 3.2 l 0.8 nf 1}
 XMP2 sky130_fd_pr__pfet_01v8 {w 3.2 l 0.8 nf 1}
 XMS1 sky130_fd_pr__pfet_01v8 {w 0.5 l 8 nf 1}
 XMS2 sky130_fd_pr__nfet_01v8 {w 1.6 l 0.8 nf 1}
 XMS3 sky130_fd_pr__nfet_01v8 {w 0.5 l 0.8 nf 1}
 XR5  sky130_fd_pr__res_high_po_0p35 {w 1.0 wmax 1.0 l 1.0}
 XR9  sky130_fd_pr__res_xhigh_po_0p35 {w 0.6 wmax 0.6 l 1.45}
 XC1  sky130_fd_pr__cap_mim_m3_1 {w 30 l 30}
}
set mosx {m 1 conn_gates 1 topc 1 botc 0 guard 1 full_metal 1 doports 1}
cellname create r2_gen_scratch; load r2_gen_scratch
set x 0
foreach {n g p} $devs {
  set new r2_[string range $n 1 end]
  if {[file exists $R/$new.mag]} { error "STOP: $new.mag exists" }
  if {[string match *fet* $g]} { set p [concat $p $mosx] }
  box values ${x}um 0um ${x}um 0um
  set before [cellname list children r2_gen_scratch]
  if {[catch {eval magic::gencell sky130::$g $n $p} e]} { error "GENFAIL $n: $e" }
  set c ""
  foreach k [cellname list children r2_gen_scratch] { if {[lsearch $before $k] < 0} { set c $k } }
  if {$c eq ""} { error "no new cell for $n (shared master?)" }
  cellname rename $c $new
  puts "GEN $n -> $c -> $new"
  set x [expr {$x + 50}]
}
foreach c [cellname list children r2_gen_scratch] {
  load $c; select top cell; drc check; drc catchup
  puts "DRC $c [drc list count total]"
  save $R/$c
}
quit -noprompt
