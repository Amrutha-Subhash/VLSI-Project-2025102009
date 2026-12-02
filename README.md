# VLSI Design Course Project — Amrutha S (2025102009)

| Part | Topic |
|---|---|
| I | 4-bit carry look-ahead adder (Sklansky prefix), static CMOS, 180 nm: schematic, MAGIC layout, post-layout NGSPICE |
| II | SIMD-reconfigurable 8-bit adder (two CLA4 + carry-gating cell): layout, post-layout delay / power / EDP penalties |
| III | Verilog of both adders (exhaustive testbenches) and FPGA implementation on the RealDigital Boolean board (Spartan-7 XC7S50) with oscilloscope captures |

- **Report:** [`Amrutha_S_2025102009.pdf`](Amrutha_S_2025102009.pdf) (Parts I, II and III in one file)
- **Design files:** [`Amrutha_S_2025102009_code/`](Amrutha_S_2025102009_code/) — see its [README](Amrutha_S_2025102009_code/README.md) for the folder layout
- **Technology files used:** `TSMC_180nm.txt` (NGSPICE model) and `SCN6M_DEEP.09.tech27` (MAGIC)

Tools: MAGIC 8.3, NGSPICE 47, Icarus Verilog, Vivado 2026.1, Python 3 with matplotlib.

**AI use:** An AI assistant (Claude) was used, with the instructor's permission, for scripting the
layout/simulation flow, generating report text and debugging. The FPGA build, hardware testing and
oscilloscope measurements were done by me.

Quick check of the Verilog (needs Icarus Verilog):
```
cd Amrutha_S_2025102009_code/part3_verilog/simd8
iverilog -o tb.vvp tb_simd8.v simd8_reg.v simd8.v cla4.v && vvp tb.vvp
```
