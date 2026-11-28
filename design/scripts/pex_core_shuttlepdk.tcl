# Parasitic (R+C) extraction of duth_opamp_core. Flattened copy is built in memory only (never saved).
set L $::env(BUILD)/magic
cd $L/pex_shuttlepdk
addpath $L
load $L/duth_opamp_core
flatten duth_opamp_core_pexflat
load duth_opamp_core_pexflat
select top cell
# (default sky130 extract style: um units, matching .option scale=1e-6 in the sky130 lib)
extract do local
extract do capacitance
extract do coupling
extract do resistance
extract do adjust
extract all
ext2sim labels on
ext2sim
extresist tolerance 10
extresist all
ext2spice lvs
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice -o $L/pex_shuttlepdk/duth_opamp_core_pex_rc.spice
puts "PEX_RC_DONE"
# C-only variant (no extresist) for comparison
ext2spice extresist off
ext2spice -o $L/pex_shuttlepdk/duth_opamp_core_pex_c.spice
puts "PEX_C_DONE"
quit -noprompt
