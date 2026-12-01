// SIMD-reconfigurable 8-bit adder (Part II), same structure as the transistor
// design: two instances of the 4-bit CLA (cla4.v) and a carry-gating cell on
// the inter-block carry.
//   simd_mode = 0 : one 8-bit addition   {c8, s} = a + b + c0
//   simd_mode = 1 : two 4-bit additions  {c4, s[3:0]} = a[3:0] + b[3:0] + c0
//                                        {c8, s[7:4]} = a[7:4] + b[7:4]
// c4 (CLA0 carry-out) is brought out so the low lane's carry is visible in
// dual mode.
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module simd8 (
    input  wire [7:0] a,
    input  wire [7:0] b,
    input  wire       c0,
    input  wire       simd_mode,
    output wire [7:0] s,
    output wire       c4,
    output wire       c8
);
    wire c4g;

    cla4 cla0 (.a(a[3:0]), .b(b[3:0]), .c0(c0),  .s(s[3:0]), .c4(c4));

    // carry-gating cell: c4g = c4 AND (NOT simd_mode)
    // (transistor level: NAND2(c4, ~mode) followed by an inverter)
    assign c4g = c4 & ~simd_mode;

    cla4 cla1 (.a(a[7:4]), .b(b[7:4]), .c0(c4g), .s(s[7:4]), .c4(c8));
endmodule

`default_nettype wire
