load BLK_CGATE -force
select clear
box values -100 -100 199 208
erase
box values 0 0 1 1
getcell INV child 0 0
identify cg_im
box values 18 0 19 1
getcell NAND2 child 0 0
identify cg_n
box values 45 0 46 1
getcell INV child 0 0
identify cg_o
box values 63 0 64 1
getcell INV child 0 0
identify cg_o1
box values 81 0 82 1
getcell INV child 0 0
identify cg_o2
select clear
box values -16 90 99 98
paint metal1
box values 0 0 115 8
paint metal1
box values -14 93 -13 94
label vdd! c metal1
box values 112 3 113 4
label gnd! c metal1
box values 57 41 98 46
paint metal3
box values 58 41 61 55
paint metal2
box values 57 41 62 46
paint m3c
box values 76 41 79 55
paint metal2
box values 75 41 80 46
paint m3c
box values 94 41 97 55
paint metal2
box values 93 41 98 46
paint m3c
box values 59 43 60 44
label cg c metal3
box values 12 41 44 46
paint metal3
box values 13 41 16 55
paint metal2
box values 12 41 17 46
paint m3c
box values 40 41 43 55
paint metal2
box values 39 41 44 46
paint m3c
box values 14 43 15 44
label cg_mb c metal3
box values 30 59 89 64
paint metal3
box values 31 50 34 64
paint metal2
box values 30 59 35 64
paint m3c
box values 49 50 52 64
paint metal2
box values 48 59 53 64
paint m3c
box values 67 50 70 64
paint metal2
box values 66 59 71 64
paint m3c
box values 85 50 88 64
paint metal2
box values 84 59 89 64
paint m3c
box values 32 61 33 62
label cg_x c metal3
box values 21 50 26 55
paint metal2
box values 23 52 24 53
label cy c metal2
box values 3 50 8 55
paint metal2
box values 5 52 6 53
label mode c metal2
save BLK_CGATE

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT BLK_CGATE $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_CGATE.raw.spice
quit -noprompt
