# rev4_logo (EXPERIMENTAL): rev3 wrapper + one instance of the floating met4 logo cell. Nothing else changes.
# env: R4 = variant work directory (contains copies of the rev3 mag files), LOGO_GDS, LOGO_X, LOGO_Y (um, cell origin)
# The rev3 production files are never read for writing: R4 holds copies.
set R4 $::env(R4)
# MAGDIR (optional): directory holding the rev3 .mag copies; default R4/mag
set MD [expr {[info exists ::env(MAGDIR)] ? $::env(MAGDIR) : "$R4/mag"}]
set TOP tt_um_duth_opamp
cd $MD
addpath $MD
if {[file exists $MD/tt_um_duth_opamp_logo.mag]} { error "STOP: logo mag exists in $MD" }
# 1) import the generated logo GDS as its own hierarchical cell and save it as editable Magic geometry
gds read $::env(LOGO_GDS)
load tt_um_duth_opamp_logo
select top cell
puts "LOGO_BBOX [box values]"
if {![file exists $::env(LOGO_GDS)] || [lindex [box values] 2] < 1000} { error "STOP: logo GDS missing or logo cell empty" }
save tt_um_duth_opamp_logo
# (cell names are given without a path: Magic 8.3 otherwise names the cell after the full path)
# 2) load the rev3 wrapper copy and place the logo
load $TOP
proc um {v} { return [format %.3fum $v] }
box values [um $::env(LOGO_X)] [um $::env(LOGO_Y)] [um $::env(LOGO_X)] [um $::env(LOGO_Y)]
set u [getcell tt_um_duth_opamp_logo child 0 0]
if {$u eq ""} { error "STOP: getcell failed" }
identify Xlogo
select clear
# 3) DRC (full) of every cell in memory
drc style drc(full)
set tot 0
foreach c [cellname list allcells] {
  if {$c eq "(UNNAMED)"} continue
  load $c; select top cell; drc check; drc catchup
  set n [drc list count total]; if {$n eq ""} {set n 0}
  puts "DRCFULL $c $n"; incr tot $n
}
puts "DRCFULL_ALLCELLS_TOTAL=$tot"
load $TOP
save $TOP
# 4) export (same commands as rev3 export.tcl)
file mkdir $R4/gds $R4/lef
gds write $R4/gds/tt_um_duth_opamp.gds
lef write $R4/lef/tt_um_duth_opamp.lef -hide -pinonly
puts "EXPORTED"
quit -noprompt
