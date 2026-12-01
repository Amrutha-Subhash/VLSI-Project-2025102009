load BLK_DFF -force
select clear
box values -100 -100 334 208
erase
box values 0 0 1 1
getcell INV child 0 0
identify f_ick
box values 18 0 19 1
getcell TG child 0 0
identify f_t1
box values 54 0 55 1
getcell INV child 0 0
identify f_im1
box values 72 0 73 1
getcell INV child 0 0
identify f_im2
box values 90 0 91 1
getcell TG child 0 0
identify f_t2
box values 126 0 127 1
getcell TG child 0 0
identify f_t3
box values 162 0 163 1
getcell INV child 0 0
identify f_is1
box values 180 0 181 1
getcell INV child 0 0
identify f_is2
box values 198 0 199 1
getcell TG child 0 0
identify f_t4
select clear
box values -16 90 234 98
paint metal1
box values 0 0 250 8
paint metal1
box values -14 93 -13 94
label vdd! c metal1
box values 247 3 248 4
label gnd! c metal1
box values 3 59 233 64
paint metal3
box values 4 50 7 64
paint metal2
box values 3 59 8 64
paint m3c
box values 49 50 52 64
paint metal2
box values 48 59 53 64
paint m3c
box values 94 50 97 64
paint metal2
box values 93 59 98 64
paint m3c
box values 130 50 133 64
paint metal2
box values 129 59 134 64
paint m3c
box values 229 50 232 64
paint metal2
box values 228 59 233 64
paint m3c
box values 5 61 6 62
label clk c metal3
box values 30 50 35 55
paint metal2
box values 32 52 33 53
label d c metal2
box values 12 41 206 46
paint metal3
box values 13 41 16 55
paint metal2
box values 12 41 17 46
paint m3c
box values 22 41 25 55
paint metal2
box values 21 41 26 46
paint m3c
box values 121 41 124 55
paint metal2
box values 120 41 125 46
paint m3c
box values 157 41 160 55
paint metal2
box values 156 41 161 46
paint m3c
box values 202 41 205 55
paint metal2
box values 201 41 206 46
paint m3c
box values 14 43 15 44
label f_cb c metal3
box values 84 32 143 37
paint metal3
box values 85 32 88 55
paint metal2
box values 84 32 89 37
paint m3c
box values 103 32 106 55
paint metal2
box values 102 32 107 37
paint m3c
box values 139 32 142 55
paint metal2
box values 138 32 143 37
paint m3c
box values 86 34 87 35
label f_qm c metal3
box values 39 68 116 73
paint metal3
box values 40 50 43 73
paint metal2
box values 39 68 44 73
paint m3c
box values 58 50 61 73
paint metal2
box values 57 68 62 73
paint m3c
box values 112 50 115 73
paint metal2
box values 111 68 116 73
paint m3c
box values 41 70 42 71
label f_xm c metal3
box values 66 32 80 37
paint metal3
box values 67 32 70 55
paint metal2
box values 66 32 71 37
paint m3c
box values 76 32 79 55
paint metal2
box values 75 32 80 37
paint m3c
box values 68 34 69 35
label f_xmb c metal3
box values 147 68 224 73
paint metal3
box values 148 50 151 73
paint metal2
box values 147 68 152 73
paint m3c
box values 166 50 169 73
paint metal2
box values 165 68 170 73
paint m3c
box values 220 50 223 73
paint metal2
box values 219 68 224 73
paint m3c
box values 149 70 150 71
label f_xs c metal3
box values 174 32 188 37
paint metal3
box values 175 32 178 55
paint metal2
box values 174 32 179 37
paint m3c
box values 184 32 187 55
paint metal2
box values 183 32 188 37
paint m3c
box values 176 34 177 35
label f_xsb c metal3
box values 192 32 215 37
paint metal3
box values 193 32 196 55
paint metal2
box values 192 32 197 37
paint m3c
box values 211 32 214 55
paint metal2
box values 210 32 215 37
paint m3c
box values 194 34 195 35
label q c metal3
save BLK_DFF

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT BLK_DFF $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_DFF.raw.spice
quit -noprompt
