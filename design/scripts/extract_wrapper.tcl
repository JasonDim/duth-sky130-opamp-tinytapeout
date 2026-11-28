set M $::env(BUILD)/magic
cd $M/../lvs
addpath $M
load $M/tt_um_duth_opamp
select top cell
extract all
ext2spice lvs
ext2spice -o $M/../lvs/tt_um_duth_opamp.spice
quit -noprompt
