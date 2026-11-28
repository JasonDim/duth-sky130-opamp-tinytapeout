# R9 = res_xhigh_po W=0.6: generated URPM is 1.0um wide (< rpm.1 1.27um). Widen the implant via the
# PDK mask-hints mechanism (URPM is 'mask-hints URPM' in sky130A.tech). Resistor body/contacts unchanged.
set R $::env(BUILD)/magic
drc style drc(full)
load $R/r2_R9
property MASKHINTS_URPM "-70 -301 70 301"   ;# session units = 2x file units; file gets -140 -602 140 602 = +-0.70 x +-3.01 um
select top cell; drc check; drc catchup
set n [drc list count total]; puts "R9_DRC_FULL=$n"
if {$n ne "0"} { error "STOP: R9 still has DRC errors" }
save $R/r2_R9
puts "SAVED r2_R9"
quit -noprompt
