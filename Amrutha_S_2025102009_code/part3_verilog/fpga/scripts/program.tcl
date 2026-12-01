# Program the Boolean board over USB (JTAG):
#   vivado -mode batch -source scripts/program.tcl
set here [file normalize [file dirname [info script]]/..]
open_hw_manager
connect_hw_server
open_hw_target
set dev [lindex [get_hw_devices xc7s50*] 0]
current_hw_device $dev
set_property PROGRAM.FILE $here/build/boolean_top.bit $dev
program_hw_devices $dev
puts "programmed $dev"
