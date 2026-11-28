drc style drc(full)
set tot 0
foreach f [lsort [glob $::env(BUILD)/magic/r2_*.mag]] {
  set c [file rootname [file tail $f]]
  load $f; select top cell; drc check; drc catchup
  set n [drc list count total]; if {$n eq ""} {set n 0}
  puts "DRCFULL $c $n [drc listall why]"; incr tot $n
}
puts "DRCFULL_PRIMS_TOTAL=$tot"
quit -noprompt
