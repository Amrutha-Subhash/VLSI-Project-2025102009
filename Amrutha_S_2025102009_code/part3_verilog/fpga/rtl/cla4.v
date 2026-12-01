// 4-bit carry look-ahead adder, Fig. 1(ii) of the assignment.
// Same structure as the Part I transistor design:
//   P/G block : p_i = a_i ^ b_i,  g_i = a_i & b_i
//   Carry block: Sklansky parallel prefix, every carry computed from P, G and c0
//                (no bit-to-bit ripple); expanding the prefix terms gives the
//                textbook c_{i+1} = g_i + p_i g_{i-1} + ... + p_i...p_0 c_0
//   Sum block : s_i = p_i ^ c_i
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module cla4 (
    input  wire [3:0] a,
    input  wire [3:0] b,
    input  wire       c0,
    output wire [3:0] s,
    output wire       c4
);
    // ---- P/G block ----
    wire [3:0] p = a ^ b;
    wire [3:0] g = a & b;

    // ---- carry look-ahead block (Sklansky prefix) ----
    // level 1: (G,P)_{1:0}, (G,P)_{3:2}
    wire G10 = g[1] | (p[1] & g[0]);
    wire P10 = p[1] & p[0];
    wire G32 = g[3] | (p[3] & g[2]);
    wire P32 = p[3] & p[2];
    // level 2: (G,P)_{2:0}, (G,P)_{3:0}
    wire G20 = g[2] | (p[2] & G10);
    wire P20 = p[2] & P10;
    wire G30 = G32 | (P32 & G10);
    wire P30 = P32 & P10;
    // carries: c_{i+1} = G_{i:0} + P_{i:0} c0
    wire c1 = g[0] | (p[0] & c0);
    wire c2 = G10  | (P10  & c0);
    wire c3 = G20  | (P20  & c0);
    assign c4 = G30 | (P30 & c0);

    // ---- sum block ----
    assign s = p ^ {c3, c2, c1, c0};
endmodule

`default_nettype wire
