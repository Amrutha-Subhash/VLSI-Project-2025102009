load BLK_INV
select top cell
expand
flatten BLK_INV_flat
load BLK_INV_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_INV [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_INV_flat.raw.spice
load BLK_NAND2
select top cell
expand
flatten BLK_NAND2_flat
load BLK_NAND2_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_NAND2 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_NAND2_flat.raw.spice
load BLK_XOR2
select top cell
expand
flatten BLK_XOR2_flat
load BLK_XOR2_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_XOR2 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_XOR2_flat.raw.spice
load BLK_DFF
select top cell
expand
flatten BLK_DFF_flat
load BLK_DFF_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_DFF [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_DFF_flat.raw.spice
load BLK_PG
select top cell
expand
flatten BLK_PG_flat
load BLK_PG_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_PG [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_PG_flat.raw.spice
load BLK_CARRY
select top cell
expand
flatten BLK_CARRY_flat
load BLK_CARRY_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_CARRY [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_CARRY_flat.raw.spice
load BLK_SUM
select top cell
expand
flatten BLK_SUM_flat
load BLK_SUM_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_SUM [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_SUM_flat.raw.spice
load CLA4_CORE
select top cell
expand
flatten CLA4_CORE_flat
load CLA4_CORE_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC CLA4_CORE [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o CLA4_CORE_flat.raw.spice
load CLA4_TOP
select top cell
expand
flatten CLA4_TOP_flat
load CLA4_TOP_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC CLA4_TOP [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o CLA4_TOP_flat.raw.spice
quit -noprompt
