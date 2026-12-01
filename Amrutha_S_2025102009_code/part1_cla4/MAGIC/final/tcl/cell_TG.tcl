load TG -force
select clear
box values 0 0 36 100
erase
box values -3 0 40 50
paint pwell
box values -3 50 40 100
paint nwell
box values 0 0 36 9
paint pselect
box values 0 9 36 25
paint nselect
box values 0 63 36 89
paint pselect
box values 0 89 36 100
paint nselect
box values 0 0 36 8
paint metal1
box values 0 90 36 98
paint metal1
box values 3 3 7 7
paint psc
box values 3 92 7 96
paint nsc
box values 12 12 25 22
paint ndiffusion
box values 12 66 25 86
paint pdiffusion
box values 12 13 16 21
paint ndc
box values 12 67 16 85
paint pdc
box values 21 13 25 21
paint ndc
box values 21 67 25 85
paint pdc
box values 12 13 16 85
paint metal1
box values 21 13 25 85
paint metal1
box values 17 9 19 39
paint poly
box values 17 45 19 89
paint poly
box values 3 36 7 40
paint pc
box values 3 37 19 39
paint poly
box values 3 36 7 55
paint metal1
box values 3 50 8 55
paint m2c
box values 12 50 17 55
paint m2c
box values 21 50 26 55
paint m2c
box values 30 44 34 48
paint pc
box values 17 45 34 47
paint poly
box values 30 44 34 55
paint metal1
box values 30 50 35 55
paint m2c
box values 12 4 13 5
label gnd! c metal1
box values 12 94 13 95
label vdd! c metal1
box values 5 49 6 50
label EN c metal1
box values 14 49 15 50
label A c metal1
box values 23 49 24 50
label B c metal1
box values 32 49 33 50
label ENB c metal1
save TG

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT TG $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice lvs
ext2spice -o TG.ext.spice
quit -noprompt
