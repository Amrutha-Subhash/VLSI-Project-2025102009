// Complete circuit of Fig. 1(i): input registers (a, b, cin) -> 4-bit CLA ->
// output registers (sum, cout), all on one rising-edge clock.
// A vector present before edge k is captured at edge k; its sum is captured
// at edge k+1 (two rising edges of latency, as in the Part I NGSPICE test).
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module cla4_reg (
    input  wire       clk,
    input  wire [3:0] a,
    input  wire [3:0] b,
    input  wire       cin,
    output reg  [3:0] sum,
    output reg        cout
);
    reg  [3:0] qa, qb;
    reg        qc;
    wire [3:0] s;
    wire       c4;

    always @(posedge clk) begin      // 9 input flip-flops
        qa <= a;
        qb <= b;
        qc <= cin;
    end

    cla4 u_cla (.a(qa), .b(qb), .c0(qc), .s(s), .c4(c4));

    always @(posedge clk) begin      // 5 output flip-flops
        sum  <= s;
        cout <= c4;
    end
endmodule

`default_nettype wire
