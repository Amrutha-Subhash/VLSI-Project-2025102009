// Registered SIMD 8-bit adder, as in Fig. 1(i) of Part I: input registers
// (a, b, c0, simd_mode) -> simd8 -> output registers (s, c4, c8).
// A vector present before rising edge k is captured at edge k and its result
// is captured at edge k+1.
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module simd8_reg (
    input  wire       clk,
    input  wire [7:0] a,
    input  wire [7:0] b,
    input  wire       c0,
    input  wire       simd_mode,
    output reg  [7:0] s,
    output reg        c4,
    output reg        c8
);
    reg  [7:0] qa, qb;
    reg        qc, qm;
    wire [7:0] sd;
    wire       c4d, c8d;

    always @(posedge clk) begin
        qa <= a; qb <= b; qc <= c0; qm <= simd_mode;
    end

    simd8 u_add (.a(qa), .b(qb), .c0(qc), .simd_mode(qm), .s(sd), .c4(c4d), .c8(c8d));

    always @(posedge clk) begin
        s <= sd; c4 <= c4d; c8 <= c8d;
    end
endmodule

`default_nettype wire
