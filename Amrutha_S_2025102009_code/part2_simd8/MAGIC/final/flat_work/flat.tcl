load BLK_CGATE
select top cell
expand
flatten BLK_CGATE_flat
load BLK_CGATE_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BLK_CGATE [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_CGATE_flat.raw.spice
load SIMD8_CORE
select top cell
expand
flatten SIMD8_CORE_flat
load SIMD8_CORE_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC SIMD8_CORE [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o SIMD8_CORE_flat.raw.spice
load BASE8_CORE
select top cell
expand
flatten BASE8_CORE_flat
load BASE8_CORE_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC BASE8_CORE [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BASE8_CORE_flat.raw.spice
load SIMD8_CG1
select top cell
expand
flatten SIMD8_CG1_flat
load SIMD8_CG1_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC SIMD8_CG1 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o SIMD8_CG1_flat.raw.spice
load SIMD8_CG2
select top cell
expand
flatten SIMD8_CG2_flat
load SIMD8_CG2_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC SIMD8_CG2 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o SIMD8_CG2_flat.raw.spice
load SIMD8_CG3
select top cell
expand
flatten SIMD8_CG3_flat
load SIMD8_CG3_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC SIMD8_CG3 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o SIMD8_CG3_flat.raw.spice
load SIMD8_CG4
select top cell
expand
flatten SIMD8_CG4_flat
load SIMD8_CG4_flat
select top cell
drc euclidean on
drc check
drc catchup
puts "FLATDRC SIMD8_CG4 [drc list count total]"
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o SIMD8_CG4_flat.raw.spice
quit -noprompt
