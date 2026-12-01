load BLK_PG -force
select clear
box values -100 -100 604 208
erase
box values 0 0 1 1
getcell NAND2 child 0 0
identify pg0_n1
box values 27 0 28 1
getcell INV child 0 0
identify pg0_ig
box values 45 0 46 1
getcell NAND2 child 0 0
identify pg0_n2
box values 72 0 73 1
getcell NAND2 child 0 0
identify pg0_n3
box values 99 0 100 1
getcell NAND2 child 0 0
identify pg0_n4
box values 126 0 127 1
getcell NAND2 child 0 0
identify pg1_n1
box values 153 0 154 1
getcell INV child 0 0
identify pg1_ig
box values 171 0 172 1
getcell NAND2 child 0 0
identify pg1_n2
box values 198 0 199 1
getcell NAND2 child 0 0
identify pg1_n3
box values 225 0 226 1
getcell NAND2 child 0 0
identify pg1_n4
box values 252 0 253 1
getcell NAND2 child 0 0
identify pg2_n1
box values 279 0 280 1
getcell INV child 0 0
identify pg2_ig
box values 297 0 298 1
getcell NAND2 child 0 0
identify pg2_n2
box values 324 0 325 1
getcell NAND2 child 0 0
identify pg2_n3
box values 351 0 352 1
getcell NAND2 child 0 0
identify pg2_n4
box values 378 0 379 1
getcell NAND2 child 0 0
identify pg3_n1
box values 405 0 406 1
getcell INV child 0 0
identify pg3_ig
box values 423 0 424 1
getcell NAND2 child 0 0
identify pg3_n2
box values 450 0 451 1
getcell NAND2 child 0 0
identify pg3_n3
box values 477 0 478 1
getcell NAND2 child 0 0
identify pg3_n4
select clear
box values -16 90 504 98
paint metal1
box values 0 0 520 8
paint metal1
box values -14 93 -13 94
label vdd! c metal1
box values 517 3 518 4
label gnd! c metal1
box values 3 68 53 73
paint metal3
box values 4 50 7 73
paint metal2
box values 3 68 8 73
paint m3c
box values 49 50 52 73
paint metal2
box values 48 68 53 73
paint m3c
box values 5 70 6 71
label a0 c metal3
box values 129 68 179 73
paint metal3
box values 130 50 133 73
paint metal2
box values 129 68 134 73
paint m3c
box values 175 50 178 73
paint metal2
box values 174 68 179 73
paint m3c
box values 131 70 132 71
label a1 c metal3
box values 255 68 305 73
paint metal3
box values 256 50 259 73
paint metal2
box values 255 68 260 73
paint m3c
box values 301 50 304 73
paint metal2
box values 300 68 305 73
paint m3c
box values 257 70 258 71
label a2 c metal3
box values 381 68 431 73
paint metal3
box values 382 50 385 73
paint metal2
box values 381 68 386 73
paint m3c
box values 427 50 430 73
paint metal2
box values 426 68 431 73
paint m3c
box values 383 70 384 71
label a3 c metal3
box values 21 41 80 46
paint metal3
box values 22 41 25 55
paint metal2
box values 21 41 26 46
paint m3c
box values 76 41 79 55
paint metal2
box values 75 41 80 46
paint m3c
box values 23 43 24 44
label b0 c metal3
box values 147 41 206 46
paint metal3
box values 148 41 151 55
paint metal2
box values 147 41 152 46
paint m3c
box values 202 41 205 55
paint metal2
box values 201 41 206 46
paint m3c
box values 149 43 150 44
label b1 c metal3
box values 273 41 332 46
paint metal3
box values 274 41 277 55
paint metal2
box values 273 41 278 46
paint m3c
box values 328 41 331 55
paint metal2
box values 327 41 332 46
paint m3c
box values 275 43 276 44
label b2 c metal3
box values 399 41 458 46
paint metal3
box values 400 41 403 55
paint metal2
box values 399 41 404 46
paint m3c
box values 454 41 457 55
paint metal2
box values 453 41 458 46
paint m3c
box values 401 43 402 44
label b3 c metal3
box values 39 50 44 55
paint metal2
box values 41 52 42 53
label g0 c metal2
box values 165 50 170 55
paint metal2
box values 167 52 168 53
label g1 c metal2
box values 291 50 296 55
paint metal2
box values 293 52 294 53
label g2 c metal2
box values 417 50 422 55
paint metal2
box values 419 52 420 53
label g3 c metal2
box values 111 50 116 55
paint metal2
box values 113 52 114 53
label p0 c metal2
box values 237 50 242 55
paint metal2
box values 239 52 240 53
label p1 c metal2
box values 363 50 368 55
paint metal2
box values 365 52 366 53
label p2 c metal2
box values 489 50 494 55
paint metal2
box values 491 52 492 53
label p3 c metal2
box values 12 59 98 64
paint metal3
box values 13 50 16 64
paint metal2
box values 12 59 17 64
paint m3c
box values 31 50 34 64
paint metal2
box values 30 59 35 64
paint m3c
box values 67 50 70 64
paint metal2
box values 66 59 71 64
paint m3c
box values 94 50 97 64
paint metal2
box values 93 59 98 64
paint m3c
box values 14 61 15 62
label pg0_x1 c metal3
box values 57 68 107 73
paint metal3
box values 58 50 61 73
paint metal2
box values 57 68 62 73
paint m3c
box values 103 50 106 73
paint metal2
box values 102 68 107 73
paint m3c
box values 59 70 60 71
label pg0_x2 c metal3
box values 84 41 125 46
paint metal3
box values 85 41 88 55
paint metal2
box values 84 41 89 46
paint m3c
box values 121 41 124 55
paint metal2
box values 120 41 125 46
paint m3c
box values 86 43 87 44
label pg0_x3 c metal3
box values 138 59 224 64
paint metal3
box values 139 50 142 64
paint metal2
box values 138 59 143 64
paint m3c
box values 157 50 160 64
paint metal2
box values 156 59 161 64
paint m3c
box values 193 50 196 64
paint metal2
box values 192 59 197 64
paint m3c
box values 220 50 223 64
paint metal2
box values 219 59 224 64
paint m3c
box values 140 61 141 62
label pg1_x1 c metal3
box values 183 68 233 73
paint metal3
box values 184 50 187 73
paint metal2
box values 183 68 188 73
paint m3c
box values 229 50 232 73
paint metal2
box values 228 68 233 73
paint m3c
box values 185 70 186 71
label pg1_x2 c metal3
box values 210 41 251 46
paint metal3
box values 211 41 214 55
paint metal2
box values 210 41 215 46
paint m3c
box values 247 41 250 55
paint metal2
box values 246 41 251 46
paint m3c
box values 212 43 213 44
label pg1_x3 c metal3
box values 264 59 350 64
paint metal3
box values 265 50 268 64
paint metal2
box values 264 59 269 64
paint m3c
box values 283 50 286 64
paint metal2
box values 282 59 287 64
paint m3c
box values 319 50 322 64
paint metal2
box values 318 59 323 64
paint m3c
box values 346 50 349 64
paint metal2
box values 345 59 350 64
paint m3c
box values 266 61 267 62
label pg2_x1 c metal3
box values 309 68 359 73
paint metal3
box values 310 50 313 73
paint metal2
box values 309 68 314 73
paint m3c
box values 355 50 358 73
paint metal2
box values 354 68 359 73
paint m3c
box values 311 70 312 71
label pg2_x2 c metal3
box values 336 41 377 46
paint metal3
box values 337 41 340 55
paint metal2
box values 336 41 341 46
paint m3c
box values 373 41 376 55
paint metal2
box values 372 41 377 46
paint m3c
box values 338 43 339 44
label pg2_x3 c metal3
box values 390 59 476 64
paint metal3
box values 391 50 394 64
paint metal2
box values 390 59 395 64
paint m3c
box values 409 50 412 64
paint metal2
box values 408 59 413 64
paint m3c
box values 445 50 448 64
paint metal2
box values 444 59 449 64
paint m3c
box values 472 50 475 64
paint metal2
box values 471 59 476 64
paint m3c
box values 392 61 393 62
label pg3_x1 c metal3
box values 435 68 485 73
paint metal3
box values 436 50 439 73
paint metal2
box values 435 68 440 73
paint m3c
box values 481 50 484 73
paint metal2
box values 480 68 485 73
paint m3c
box values 437 70 438 71
label pg3_x2 c metal3
box values 462 41 503 46
paint metal3
box values 463 41 466 55
paint metal2
box values 462 41 467 46
paint m3c
box values 499 41 502 55
paint metal2
box values 498 41 503 46
paint m3c
box values 464 43 465 44
label pg3_x3 c metal3
save BLK_PG

select top cell
drc euclidean on
drc check
drc catchup
set n [drc list count total]
puts "DRCCOUNT BLK_PG $n"
foreach {msg boxes} [drc listall why] {
    puts "DRCWHY [llength $boxes] :: $msg :: [lrange $boxes 0 2]"
}
extract all
ext2spice scale off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top off
ext2spice -o BLK_PG.raw.spice
quit -noprompt
