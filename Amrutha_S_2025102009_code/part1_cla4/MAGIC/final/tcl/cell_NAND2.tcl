load NAND2 -force
select clear
box values 0 0 27 100
erase
box values -3 0 31 50
paint pwell
box values -3 50 31 100
paint nwell
box values 0 0 27 9
paint pselect
box values 0 9 27 35
paint nselect
box values 0 63 27 89
paint pselect
box values 0 89 27 100
paint nselect
box values 0 0 27 8
paint metal1
box values 0 90 27 98
paint metal1
box values 3 3 7 7
paint psc
box values 3 92 7 96
paint nsc
box values 3 12 25 32
paint ndiffusion
box values 3 66 25 86
paint pdiffusion
box values 8 9 10 89
paint poly
box values 17 9 19 89
paint poly
box values 3 13 7 31
paint ndc
box values 21 13 25 31
paint ndc
box values 21 0 25 31
paint metal1
box values 3 67 7 85
paint pdc
box values 3 67 7 98
paint metal1
box values 21 67 25 85
paint pdc
box values 21 67 25 98
paint metal1
box values 12 67 16 85
paint pdc
box values 3 13 7 40
paint metal1
box values 3 36 16 40
paint metal1
box values 12 36 16 85
paint metal1
box values 3 44 7 48
paint pc
box values 3 44 10 48
paint poly
box values 3 44 7 55
paint metal1
box values 3 50 8 55
paint m2c
box values 12 50 17 55
paint m2c
box values 21 44 25 48
paint pc
box values 17 44 25 48
paint poly
box values 21 44 25 55
paint metal1
box values 21 50 26 55
paint m2c
box values 12 4 13 5
label gnd! c metal1
box values 12 94 13 95
label vdd! c metal1
box values 5 49 6 50
label A c metal1
box values 14 49 15 50
label Y c metal1
box values 23 49 24 50
label B c metal1
save NAND2

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT NAND2 $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice lvs
ext2spice -o NAND2.ext.spice
quit -noprompt
