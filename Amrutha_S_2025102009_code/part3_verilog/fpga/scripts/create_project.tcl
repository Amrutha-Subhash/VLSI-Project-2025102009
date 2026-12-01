# Create a Vivado GUI project with all design, constraint and simulation files.
# Usage (from the boolean/ folder):
#   vivado -mode batch -source scripts/create_project.tcl
#   vivado vivado_project/simd8_boolean.xpr          (opens it in the GUI)
set here [file normalize [file dirname [info script]]/..]
set proj_dir $here/vivado_project

create_project simd8_boolean $proj_dir -part xc7s50csga324-1 -force

# design sources
add_files -fileset sources_1 [glob $here/rtl/*.v]
set_property top boolean_top [get_filesets sources_1]

# constraints
add_files -fileset constrs_1 $here/constraints/boolean.xdc

# simulation testbench
add_files -fileset sim_1 $here/sim/tb_boolean_top.v
set_property top tb_boolean_top [get_filesets sim_1]
set_property -name {xsim.simulate.runtime} -value {all} -objects [get_filesets sim_1]

update_compile_order -fileset sources_1
update_compile_order -fileset sim_1
puts "PROJECT: $proj_dir/simd8_boolean.xpr"
close_project
