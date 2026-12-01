load BLK_NAND2 -force
select clear
box values -100 -100 127 208
erase
box values 0 0 1 1
getcell NAND2 child 0 0
identify n0
select clear
box values -16 90 27 98
paint metal1
box values 0 0 43 8
paint metal1
box values -14 93 -13 94
label vdd! c metal1
box values 40 3 41 4
label gnd! c metal1
box values 3 50 8 55
paint metal2
box values 5 52 6 53
label a c metal2
box values 21 50 26 55
paint metal2
box values 23 52 24 53
label b c metal2
box values 12 50 17 55
paint metal2
box values 14 52 15 53
label y c metal2
save BLK_NAND2

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT BLK_NAND2 $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_NAND2.raw.spice
quit -noprompt
