load BLK_XOR2 -force
select clear
box values -100 -100 208 208
erase
box values 0 0 1 1
getcell NAND2 child 0 0
identify x_n1
box values 27 0 28 1
getcell NAND2 child 0 0
identify x_n2
box values 54 0 55 1
getcell NAND2 child 0 0
identify x_n3
box values 81 0 82 1
getcell NAND2 child 0 0
identify x_n4
select clear
box values -16 90 108 98
paint metal1
box values 0 0 124 8
paint metal1
box values -14 93 -13 94
label vdd! c metal1
box values 121 3 122 4
label gnd! c metal1
box values 3 41 35 46
paint metal3
box values 4 41 7 55
paint metal2
box values 3 41 8 46
paint m3c
box values 31 41 34 55
paint metal2
box values 30 41 35 46
paint m3c
box values 5 43 6 44
label a c metal3
box values 21 68 62 73
paint metal3
box values 22 50 25 73
paint metal2
box values 21 68 26 73
paint m3c
box values 58 50 61 73
paint metal2
box values 57 68 62 73
paint m3c
box values 23 70 24 71
label b c metal3
box values 12 59 80 64
paint metal3
box values 13 50 16 64
paint metal2
box values 12 59 17 64
paint m3c
box values 49 50 52 64
paint metal2
box values 48 59 53 64
paint m3c
box values 76 50 79 64
paint metal2
box values 75 59 80 64
paint m3c
box values 14 61 15 62
label x_x1 c metal3
box values 39 41 89 46
paint metal3
box values 40 41 43 55
paint metal2
box values 39 41 44 46
paint m3c
box values 85 41 88 55
paint metal2
box values 84 41 89 46
paint m3c
box values 41 43 42 44
label x_x2 c metal3
box values 66 68 107 73
paint metal3
box values 67 50 70 73
paint metal2
box values 66 68 71 73
paint m3c
box values 103 50 106 73
paint metal2
box values 102 68 107 73
paint m3c
box values 68 70 69 71
label x_x3 c metal3
box values 93 50 98 55
paint metal2
box values 95 52 96 53
label y c metal2
save BLK_XOR2

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT BLK_XOR2 $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_XOR2.raw.spice
quit -noprompt
