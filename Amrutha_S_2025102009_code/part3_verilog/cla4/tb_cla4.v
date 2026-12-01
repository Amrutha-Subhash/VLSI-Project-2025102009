// Self-checking testbench for the 4-bit CLA (cla4) and the registered circuit
// (cla4_reg).  Reference model: {cout, s} = a + b + cin.
//   Test 1: all 512 combinations of (a, b, c0) on cla4; every internal carry
//           c1..c4 is also checked against the expanded textbook equation
//           c_{i+1} = g_i + p_i g_{i-1} + ... + p_i ... p_0 c_0.
//   Test 2: the critical vector of Part I Q9, A=1111 B=0000, c0 0->1 and 1->0.
//   Test 3: cla4_reg clocked at 250 MHz with the same 16 vectors as the Part I
//           NGSPICE functional test; each result is checked two rising edges
//           after its vector is applied.
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module tb_cla4;
    integer errors = 0, checks = 0;

    // ---------------- combinational core ----------------
    reg  [3:0] a, b;
    reg        c0;
    wire [3:0] s;
    wire       c4;
    cla4 dut (.a(a), .b(b), .c0(c0), .s(s), .c4(c4));

    function [4:0] expanded_carries(input [3:0] aa, input [3:0] bb, input cc);
        reg [3:0] p, g;
        reg [4:0] c;
        begin
            p = aa ^ bb; g = aa & bb;
            c[0] = cc;
            c[1] = g[0] | (p[0] & cc);
            c[2] = g[1] | (p[1] & g[0]) | (p[1] & p[0] & cc);
            c[3] = g[2] | (p[2] & g[1]) | (p[2] & p[1] & g[0]) | (p[2] & p[1] & p[0] & cc);
            c[4] = g[3] | (p[3] & g[2]) | (p[3] & p[2] & g[1]) | (p[3] & p[2] & p[1] & g[0])
                 | (p[3] & p[2] & p[1] & p[0] & cc);
            expanded_carries = c;
        end
    endfunction

    // ---------------- registered circuit ----------------
    reg        clk = 0;
    reg  [3:0] ra = 0, rb = 0;
    reg        rcin = 0;
    wire [3:0] rsum;
    wire       rcout;
    cla4_reg dut_reg (.clk(clk), .a(ra), .b(rb), .cin(rcin), .sum(rsum), .cout(rcout));

    // the 16 vectors of the Part I functional table: {cin, b, a}
    reg [8:0] vec [0:15];
    initial begin
        vec[0]  = {1'b0, 4'b0000, 4'b0000}; vec[1]  = {1'b0, 4'b0000, 4'b1111};
        vec[2]  = {1'b1, 4'b0000, 4'b1111}; vec[3]  = {1'b0, 4'b1111, 4'b0000};
        vec[4]  = {1'b1, 4'b1111, 4'b0000}; vec[5]  = {1'b0, 4'b0011, 4'b0101};
        vec[6]  = {1'b0, 4'b1010, 4'b0101}; vec[7]  = {1'b1, 4'b0101, 4'b1010};
        vec[8]  = {1'b0, 4'b1111, 4'b1111}; vec[9]  = {1'b1, 4'b1111, 4'b1111};
        vec[10] = {1'b0, 4'b1000, 4'b0001}; vec[11] = {1'b0, 4'b0111, 4'b0111};
        vec[12] = {1'b1, 4'b1100, 4'b0011}; vec[13] = {1'b0, 4'b1001, 4'b1110};
        vec[14] = {1'b1, 4'b0001, 4'b1000}; vec[15] = {1'b0, 4'b0000, 4'b0000};
    end

    integer i, n;
    reg [4:0] want, cx;
    reg [8:0] v;

    initial begin
        $dumpfile("tb_cla4.vcd");
        $dumpvars(0, tb_cla4);

        // ---- Test 1: exhaustive ----
        for (i = 0; i < 512; i = i + 1) begin
            {c0, b, a} = i[8:0];
            #1;
            want = a + b + c0;
            cx   = expanded_carries(a, b, c0);
            checks = checks + 1;
            if ({c4, s} !== want ||
                {dut.c4, dut.c3, dut.c2, dut.c1} !== cx[4:1]) begin
                errors = errors + 1;
                $display("T1 FAIL a=%b b=%b c0=%b : got %b_%b want %b", a, b, c0, c4, s, want);
            end
        end
        $display("Test 1: %0d combinations, sum/carry and internal-carry mismatches: %0d", checks, errors);

        // ---- Test 2: critical vector of Q9 ----
        a = 4'b1111; b = 4'b0000; c0 = 0; #5;
        $display("Test 2: A=1111 B=0000 c0=0 -> c4=%b S=%b (expect 0 1111)", c4, s);
        if ({c4, s} !== 5'b0_1111) errors = errors + 1;
        c0 = 1; #5;
        $display("        A=1111 B=0000 c0=1 -> c4=%b S=%b (expect 1 0000)", c4, s);
        if ({c4, s} !== 5'b1_0000) errors = errors + 1;
        c0 = 0; #5;
        $display("        A=1111 B=0000 c0=0 -> c4=%b S=%b (expect 0 1111)", c4, s);
        if ({c4, s} !== 5'b0_1111) errors = errors + 1;
        checks = checks + 3;

        // ---- Test 3: registered circuit, 250 MHz (4 ns period) ----
        // vector n is applied half a period before rising edge n+1, which loads
        // the input registers; edge n+2 loads its result into the output
        // registers (two rising edges after the vector was applied).
        $display("Test 3: registered circuit, 250 MHz");
        $display(" cyc   A    B   cin  expected {cout,s}  got {cout,s}");
        for (n = 0; n < 16 + 1; n = n + 1) begin
            if (n < 16) begin
                v = vec[n];
                {rcin, rb, ra} = v;
            end
            #2 clk = 1;          // rising edge n+1
            #2 clk = 0;
            if (n >= 1) begin    // after edge n+1 the outputs hold the result of vector n-1
                v    = vec[n - 1];
                want = v[3:0] + v[7:4] + v[8];
                checks = checks + 1;
                $display(" %2d  %b %b  %b   %b %b            %b %b  %s", n - 1, v[3:0], v[7:4], v[8],
                         want[4], want[3:0], rcout, rsum,
                         ({rcout, rsum} === want) ? "ok" : "ERROR");
                if ({rcout, rsum} !== want) errors = errors + 1;
            end
        end

        $display("TOTAL: %0d checks, %0d errors", checks, errors);
        if (errors == 0) $display("PASS"); else $display("FAIL");
        $finish;
    end
endmodule

`default_nettype wire
