# Wrapper-level R+C extraction (rev3). Flattened copy built in memory only (never saved).
set M $::env(BUILD)/magic
cd $M/../pex_shuttlepdk
addpath $M
load $M/tt_um_duth_opamp
flatten tt_um_duth_opamp_pexflat
load tt_um_duth_opamp_pexflat
select top cell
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
ext2spice -o $M/../pex_shuttlepdk/tt_um_duth_opamp_pex_rc.spice
puts WRAPPER_PEX_DONE
quit -noprompt
