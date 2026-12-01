// Self-checking testbench for the SIMD-reconfigurable 8-bit adder.
// Reference model (behavioural, independent of the design):
//   mode 0: {c8, s} = a + b + c0 ; c4 = carry out of the low nibble
//   mode 1: {c4, s[3:0]} = a[3:0] + b[3:0] + c0 ; {c8, s[7:4]} = a[7:4] + b[7:4]
//   Test 1: exhaustive, all 2^17 (a, b, c0) combinations in BOTH modes (262144 vectors)
//   Test 2: directed carry-boundary vectors, both modes, printed as a table;
//           the first rows are the ones where the two modes must differ
//   Test 3: mode switched on the fly with operands held (A=FF B=01 C0=0)
//   Test 4: Part II critical vector, A=FF B=00, C0 0->1->0, both modes
//   Test 5: registered circuit (simd8_reg) at 100 MHz, mixed modes,
//           each result checked one edge after it is captured
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module tb_simd8;
    integer errors = 0, checks = 0;
    reg [3:0] phase = 0;          // test number, for the waveform plots

    reg  [7:0] a = 0, b = 0;
    reg        c0 = 0, mode = 0;
    wire [7:0] s;
    wire       c4, c8;
    simd8 dut (.a(a), .b(b), .c0(c0), .simd_mode(mode), .s(s), .c4(c4), .c8(c8));

    // behavioural reference: returns {c8, c4, s}
    function [9:0] ref_add(input [7:0] aa, input [7:0] bb, input cc, input mm);
        reg [4:0] lo, hi;
        begin
            lo = aa[3:0] + bb[3:0] + cc;
            hi = aa[7:4] + bb[7:4] + (mm ? 1'b0 : lo[4]);
            ref_add = {hi[4], lo[4], hi[3:0], lo[3:0]};
        end
    endfunction

    task check(input [255:0] tag);
        reg [9:0] want;
        begin
            #1;
            want = ref_add(a, b, c0, mode);
            checks = checks + 1;
            if ({c8, c4, s} !== want) begin
                errors = errors + 1;
                if (errors < 20)
                    $display("%0s FAIL mode=%b a=%h b=%h c0=%b : got c8=%b c4=%b s=%h want c8=%b c4=%b s=%h",
                             tag, mode, a, b, c0, c8, c4, s, want[9], want[8], want[7:0]);
            end
        end
    endtask

    task row;   // print one table line
        reg [9:0] want;
        begin
            #1;
            want = ref_add(a, b, c0, mode);
            checks = checks + 1;
            if ({c8, c4, s} !== want) errors = errors + 1;
            $display("  %b    %h   %h   %b  |  %b  %b  %h  |  %b  %b  %h  %s", mode, a, b, c0,
                     want[9], want[8], want[7:0], c8, c4, s,
                     ({c8, c4, s} === want) ? "ok" : "ERROR");
        end
    endtask

    // ---------------- registered circuit ----------------
    reg        clk = 0;
    reg  [7:0] ra = 0, rb = 0;
    reg        rc = 0, rm = 0;
    wire [7:0] rs;
    wire       rc4, rc8;
    simd8_reg dut_reg (.clk(clk), .a(ra), .b(rb), .c0(rc), .simd_mode(rm),
                       .s(rs), .c4(rc4), .c8(rc8));
    reg [17:0] rv [0:11];      // {mode, c0, b, a}
    initial begin
        rv[0]  = {1'b0, 1'b0, 8'h00, 8'h00}; rv[1]  = {1'b0, 1'b0, 8'h01, 8'hFF};
        rv[2]  = {1'b1, 1'b0, 8'h01, 8'hFF}; rv[3]  = {1'b0, 1'b1, 8'h00, 8'hFF};
        rv[4]  = {1'b1, 1'b1, 8'h00, 8'hFF}; rv[5]  = {1'b0, 1'b0, 8'h55, 8'hAA};
        rv[6]  = {1'b1, 1'b1, 8'h77, 8'h99}; rv[7]  = {1'b0, 1'b1, 8'h77, 8'h99};
        rv[8]  = {1'b1, 1'b0, 8'h88, 8'h88}; rv[9]  = {1'b0, 1'b0, 8'h88, 8'h88};
        rv[10] = {1'b0, 1'b0, 8'h34, 8'h12}; rv[11] = {1'b0, 1'b0, 8'h00, 8'h00};
    end

    integer i, m, n;
    reg [17:0] v;
    reg [9:0]  want;

    initial begin
        $dumpfile("tb_simd8.vcd");
        $dumpvars(0, tb_simd8);
        $dumpoff;                 // the exhaustive sweep is not dumped

        // ---- Test 1: exhaustive, both modes ----
        for (m = 0; m < 2; m = m + 1)
            for (i = 0; i < (1 << 17); i = i + 1) begin
                mode = m[0];
                {c0, b, a} = i[16:0];
                check("T1");
            end
        $display("Test 1: %0d vectors (2^17 x 2 modes), mismatches: %0d", checks, errors);
        a = 0; b = 0; c0 = 0; mode = 0; #10;
        $dumpon;
        phase = 2;

        // ---- Test 2: directed carry-boundary table ----
        $display("Test 2: directed vectors   expected     got");
        $display(" mode  A    B   c0  | c8 c4  S  | c8 c4  S");
        for (m = 0; m < 2; m = m + 1) begin
            mode = m[0];
            a = 8'hFF; b = 8'h01; c0 = 0; row;   // carry crosses the lane boundary
            a = 8'h0F; b = 8'h01; c0 = 0; row;   // low lane overflows into the high lane
            a = 8'hFF; b = 8'h00; c0 = 1; row;   // full-length propagate (critical vector)
            a = 8'h08; b = 8'h08; c0 = 0; row;
            a = 8'hF0; b = 8'h10; c0 = 0; row;   // only the high lane overflows
            a = 8'h80; b = 8'h80; c0 = 0; row;
            a = 8'hAA; b = 8'h55; c0 = 1; row;
            a = 8'h99; b = 8'h77; c0 = 1; row;
            a = 8'h12; b = 8'h34; c0 = 0; row;   // no carries: modes agree
            a = 8'h00; b = 8'h00; c0 = 0; row;
        end

        // ---- Test 3: mode switching with operands held ----
        phase = 3;
        a = 8'hFF; b = 8'h01; c0 = 0;
        mode = 0; #5; check("T3"); $display("Test 3: A=FF B=01 mode 0 -> c8=%b c4=%b S=%h (expect 1 1 00)", c8, c4, s);
        mode = 1; #5; check("T3"); $display("        A=FF B=01 mode 1 -> c8=%b c4=%b S=%h (expect 0 1 F0)", c8, c4, s);
        mode = 0; #5; check("T3"); $display("        A=FF B=01 mode 0 -> c8=%b c4=%b S=%h (expect 1 1 00)", c8, c4, s);

        // ---- Test 4: Part II critical vector, A=FF B=00, C0 toggling ----
        phase = 4;
        for (m = 0; m < 2; m = m + 1) begin
            mode = m[0]; a = 8'hFF; b = 8'h00;
            c0 = 0; #5; check("T4");
            $display("Test 4: mode %0d A=FF B=00 c0=0 -> c8=%b c4=%b S=%h", m, c8, c4, s);
            c0 = 1; #5; check("T4");
            $display("        mode %0d A=FF B=00 c0=1 -> c8=%b c4=%b S=%h", m, c8, c4, s);
            c0 = 0; #5; check("T4");
        end

        // ---- Test 5: registered circuit at 100 MHz ----
        phase = 5;
        $display("Test 5: registered circuit, 100 MHz");
        $display(" cyc mode  A   B  c0 | want c8 c4 S | got c8 c4 S");
        for (n = 0; n < 12 + 1; n = n + 1) begin
            if (n < 12) begin
                v = rv[n];
                {rm, rc, rb, ra} = v;
            end
            #5 clk = 1;
            #5 clk = 0;
            if (n >= 1) begin
                v = rv[n - 1];
                want = ref_add(v[7:0], v[15:8], v[16], v[17]);
                checks = checks + 1;
                if ({rc8, rc4, rs} !== want) errors = errors + 1;
                $display(" %2d   %b   %h  %h  %b  |    %b  %b  %h  |    %b  %b  %h  %s", n - 1, v[17],
                         v[7:0], v[15:8], v[16], want[9], want[8], want[7:0], rc8, rc4, rs,
                         ({rc8, rc4, rs} === want) ? "ok" : "ERROR");
            end
        end

        phase = 6;
        $display("TOTAL: %0d checks, %0d errors", checks, errors);
        if (errors == 0) $display("PASS"); else $display("FAIL");
        $finish;
    end
endmodule

`default_nettype wire
