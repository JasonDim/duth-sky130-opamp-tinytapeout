set M $::env(BUILD)/magic
cd $M
load $M/tt_um_duth_opamp
drc style drc(full)
set tot 0
foreach c [concat [cellname list allcells]] {
  if {$c eq "(UNNAMED)"} continue
  load $c; select top cell; drc check; drc catchup
  set n [drc list count total]; if {$n eq ""} {set n 0}
  puts "DRCFULL $c $n"; incr tot $n
}
puts "DRCFULL_ALLCELLS_TOTAL=$tot"
load $M/tt_um_duth_opamp
gds write $M/../gds/tt_um_duth_opamp.gds
lef write $M/../lef/tt_um_duth_opamp.lef -hide -pinonly
puts "EXPORTED"
quit -noprompt
