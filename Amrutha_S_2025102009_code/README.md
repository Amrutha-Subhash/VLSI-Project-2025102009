# VLSI Design Course Project: Amrutha S, 2025102009

The report is `../Amrutha_S_2025102009.pdf` (Parts I, II and III in one file).
This folder has the design files, simulation decks, logs and scripts behind it.
The given technology files are next to the report: `TSMC_180nm.txt` (NGSPICE) and `SCN6M_DEEP.09.tech27` (MAGIC).

```
part1_cla4/                 Part I: 4-bit carry look-ahead adder (Sklansky carry block)
  MAGIC/final/              layouts (*.mag), layout generator scripts, extraction, screenshots
  NGSPICE/final_flat/       schematic netlist (cells.lib), extracted netlists (post/),
                            testbenches (tb/), NGSPICE logs (logs/), plots, results/*.json
  NGSPICE/*.spice           early schematic decks quoted in the report
  evidence/                 DRC transcripts, fresh extraction comparison, number audit
part2_simd8/                Part II: SIMD-reconfigurable 8-bit adder (two CLA4 + carry gating)
  MAGIC/final/              layouts of the baseline and SIMD adders and the gating cell, extraction
  NGSPICE/final_flat/       netlists, testbenches, logs, plots, results
part3_verilog/              Part III: Verilog and FPGA
  cla4/  simd8/             RTL, testbenches, simulator output, waveform plots
  fpga/                     RealDigital Boolean board (Spartan-7 XC7S50-CSGA324-1)
    rtl/ constraints/       boolean_top.v (+ cla4.v, simd8.v), boolean.xdc
    sim/                    top-level testbench, 38 checks PASS
    scripts/                create_project.tcl, build.tcl, program.tcl
    build/                  bitstream and Vivado reports (60 LUTs, 69 FFs, WNS +6.601 ns at 100 MHz)
    scope/                  oscilloscope captures (Keysight EDUX1052A) with captions
    README.md               board controls, Pmod JA probe pins, test scenarios
```

Large waveform dumps written by NGSPICE `wrdata` for Part II (`data/`) are left out to keep the
archive small; the simulation scripts regenerate them.

Tools: magic 8.3, ngspice 47, Icarus Verilog, Vivado 2026.1, Python 3 with matplotlib.
