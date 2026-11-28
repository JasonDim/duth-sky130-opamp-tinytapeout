gds maskhints yes
gds readonly yes
gds read gds_rev3/tt_um_duth_opamp.gds
drc style drc(full)
set tot 0
foreach c [cellname list allcells] {
  if {$c eq "(UNNAMED)"} continue
  load $c; select top cell; drc check; drc catchup
  set n [drc list count total]; if {$n eq ""} {set n 0}
  puts "DRCFULL $c $n"; incr tot $n
}
puts "DRCFULL_ALLCELLS_TOTAL=$tot"
quit -noprompt
