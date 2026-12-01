# Part III Q2: FPGA implementation on the RealDigital Boolean board

Board: RealDigital Boolean, Xilinx Spartan-7 **XC7S50-CSGA324-1**, 100 MHz clock.
One bitstream holds both circuits:
- the Part I 4-bit CLA (`cla4`)
- the Part II SIMD 8-bit adder (`simd8`: two `cla4` plus the carry-gating cell)

Each circuit has input registers, then the adder, then output registers, as in Fig. 1(i). Everything runs on the 100 MHz board clock.

```
rtl/            cla4.v  simd8.v  boolean_top.v
constraints/    boolean.xdc     (pins from Real Digital's Boolean constraints file)
scripts/        build.tcl  program.tcl
sim/            tb_boolean_top.v  sim_output.txt   (38 checks, PASS)
```

## 1. Build and program

**Vivado GUI.** Create an RTL project:
1. Choose part `xc7s50csga324-1`.
2. Add every file in `rtl/` and `constraints/boolean.xdc`.
3. Set the top to `boolean_top`.
4. Run *Generate Bitstream*.
5. Use *Open Hardware Manager → Program Device*.

**Vivado batch,** from this folder:
```
vivado -mode batch -source scripts/build.tcl      # -> build/boolean_top.bit + reports
vivado -mode batch -source scripts/program.tcl    # board on USB, power switch on
```
The build writes these reports into `build/` for the report:
- `utilization.rpt`
- `timing_summary.rpt`
- `timing_adder_paths.rpt`: register-to-register paths through the adder
- `power.rpt`

Check the timing summary: the WNS at 100 MHz should be positive.

**Simulation without hardware:**
`iverilog -g2005 -o sim/tb.vvp sim/tb_boolean_top.v rtl/*.v && vvp -n sim/tb.vvp`

## 2. Controls

| Control | Function |
|---|---|
| `sw[7:0]` | operand A (sw0 = LSB) |
| `sw[15:8]` | operand B |
| `btn[0]` | hold = carry-in c0 = 1 |
| `btn[1]` | press = toggle SIMD_MODE (`led[10]`) |
| `btn[2]` | press = switch the view between SIMD8 (Part II) and CLA4 (Part I) (`led[12]` on = CLA4) |
| `btn[3]` | press = toggle AUTO test sequencer (`led[13]`) |

| Output | SIMD8 view | CLA4 view |
|---|---|---|
| `led[7:0]` | S[7:0] | `led[3:0]` = S, `led[4]` = cout |
| `led[8]`, `led[9]` | c4, c8 | off |
| `led[10]`, `led[11]` | SIMD_MODE, c0 | SIMD_MODE, c0 |
| `led[15:14]` | AUTO scenario number | same |

In the CLA4 view, A = `sw[3:0]` and B = `sw[11:8]`.

Only switches, buttons and LEDs are used (no 7-segment display). Buttons are sampled every 5 ms, which also debounces them.

## 3. Oscilloscope probe points

AUTO mode (`btn[3]`) replays a 16-step vector table, 1 µs per step, repeating every 16 µs. The probe signals are on **Pmod JA** (top row pins 1-4 = JA0-JA3, bottom row pins 7-10 = JA4-JA7; pins 5/11 = GND, 6/12 = 3.3 V):

| Pin | FPGA pin | Signal |
|---|---|---|
| JA0 | B13 | TRIG: high for 0.5 µs at the start of each 16 µs sequence. **Trigger the scope here.** |
| JA1 | A13 | c0 after the input register, i.e. the carry-in the adder sees |
| JA2 | B14 | c4 of the adder, combinational, before the output register |
| JA3 | A14 | S7 of the adder (S3 in CLA4 view), combinational |
| JA4 | E12 | c8 of the adder (cout in CLA4 view), combinational |
| JA5 | D12 | S3 of the adder, combinational |
| JA6 | C13 | SIMD_MODE after the input register |
| JA7 | C14 | unused (0) |

Ground the probes on a Pmod GND pin. Signals are 3.3 V LVCMOS.

## 4. Test scenarios (what to capture)

The AUTO vector table repeats every 16 µs:

| Steps | Scenario | Expected on the scope |
|---|---|---|
| 0–3 | **Part II critical vector, mode 0**: A=FF, B=00, c0 0→1→0→1 | c4 follows c0. S7 is the inverse of c0 (S=FF ↔ 00). c8 = c0 (LED). |
| 4–7 | same vector, **mode 1** | c4 still follows c0, but **S7 stays at 1**: the carry is gated, so S[7:4]=F |
| 8–11 | **reconfiguration**: A=FF, B=01, c0=0, mode 0/1/0/1 | c4 = 1 all the time. S7 = 0 in mode 0 (S=00, c8=1) and 1 in mode 1 (S=F0, c8=0) |
| 12–15 | mixed: 99+77+1 (mode 0 then 1), 12+34, 88+88 (mode 1) | S7 = 0, 0, 0, 0; c4 = 1, 1, 0, 1 |

### Captures for the report

1. **Whole sequence:** 2 µs/div, triggered on TRIG, with channels TRIG, c0, c4 and S7. This shows that the same c0 edges reach S7 only in mode 0.
2. **Zoom on one c0 edge in mode 0:** 2–5 ns/div if the scope is fast enough. The c0 → S7 skew is the FPGA's LUT and routing delay through the adder, including the output buffers. Compare it with the `timing_adder_paths.rpt` number.
   - It will be a few ns, much faster than the 180 nm transistor design. This is expected: the FPGA implements the same logic in a few 6-input LUTs.
3. **Manual tests:** photos of the LEDs for:
   - FF+01 in both modes
   - 0F+01 (mode 0: S=10; mode 1: S=00, c4=1)
   - the CLA4 view with 7+C → cout=1, S=3

## 5. What has been verified here

- `sim/tb_boolean_top.v` passes 38 checks: manual mode 0 and 1, the CLA4 view, every AUTO step over two passes, and the probe pins.
- The Part III simulation folders hold the exhaustive checks: CLA4 has 512 combinations, and SIMD8 has all 2^17 combinations in both modes.
- Built in Vivado 2026.1 (GUI project, run `impl_1`) and programmed on the Boolean board. Reports copied to `build/`:
  60 LUTs, 69 registers, 45 IOBs, WNS +6.601 ns at 100 MHz, adder path 3.141 ns (`timing_adder_paths.rpt`), 0.086 W total on-chip power.
- Oscilloscope captures (Keysight EDUX1052A) are in `scope/` with captions; all match the expected patterns:
  CLA4 c0/S3 and c0/cout, SIMD8 c0/S7 and c0/c8 (mode 0 carry passes, mode 1 carry gated).
