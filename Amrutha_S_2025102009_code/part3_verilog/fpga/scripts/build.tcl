# Vivado batch build (non-project mode) for the Boolean board.
#   cd Part3_Verilog/FPGA/boolean
#   vivado -mode batch -source scripts/build.tcl
# Output: build/boolean_top.bit plus utilisation and timing reports.
set part xc7s50csga324-1
set here [file normalize [file dirname [info script]]/..]
file mkdir $here/build
read_verilog [glob $here/rtl/*.v]
read_xdc $here/constraints/boolean.xdc
synth_design -top boolean_top -part $part
write_checkpoint -force $here/build/post_synth.dcp
report_utilization -file $here/build/utilization_synth.rpt
opt_design
place_design
route_design
write_checkpoint -force $here/build/post_route.dcp
report_utilization -file $here/build/utilization.rpt
report_utilization -hierarchical -file $here/build/utilization_hier.rpt
report_timing_summary -file $here/build/timing_summary.rpt
report_timing -from [get_cells {qa_reg* qb_reg* qc_reg*}] -to [get_cells {s8_reg* c8_8_reg* c4_8_reg*}] \
    -max_paths 5 -file $here/build/timing_adder_paths.rpt
report_power -file $here/build/power.rpt
write_bitstream -force $here/build/boolean_top.bit
puts "BITSTREAM: $here/build/boolean_top.bit"
