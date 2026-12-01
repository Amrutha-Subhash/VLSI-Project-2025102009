// Testbench for the FPGA top (short button-sampling / sequencer constants).
// Checks: manual SIMD8 mode 0 and 1, CLA4 view, every AUTO step, probe pins.
// Amrutha S, 2025102009
`timescale 1ns/1ps
`default_nettype none

module tb_boolean_top;
    reg clk = 0;
    always #5 clk = ~clk;                  // 100 MHz
    reg  [15:0] sw = 0;
    reg  [3:0]  btn = 0;
    wire [15:0] led;
    wire [7:0]  ja;
    wire        p0 = ja[0], p1 = ja[1], p2 = ja[2], p3 = ja[3], p4 = ja[4];
    boolean_top #(.STEP_DIV(10), .BTN_BIT(2)) dut (
        .clk(clk), .sw(sw), .btn(btn), .led(led), .JA(ja));

    integer errors = 0, checks = 0, k;
    reg [9:0] w;

    function [9:0] ref_add(input [7:0] aa, input [7:0] bb, input cc, input mm);
        reg [4:0] lo, hi;
        begin
            lo = aa[3:0] + bb[3:0] + cc;
            hi = aa[7:4] + bb[7:4] + (mm ? 1'b0 : lo[4]);
            ref_add = {hi[4], lo[4], hi[3:0], lo[3:0]};
        end
    endfunction

    task press(input integer i);
        begin
            btn[i] = 1; repeat (20) @(posedge clk);
            btn[i] = 0; repeat (20) @(posedge clk);
        end
    endtask

    task check_simd(input [7:0] aa, input [7:0] bb, input cc, input mm);
        reg [9:0] w;
        begin
            repeat (4) @(posedge clk); #1;
            w = ref_add(aa, bb, cc, mm);
            checks = checks + 1;
            if ({led[9], led[8], led[7:0]} !== w || led[10] !== mm || led[11] !== cc) begin
                errors = errors + 1;
                $display("FAIL simd mode=%b A=%h B=%h c0=%b: leds c8=%b c4=%b S=%h", mm, aa, bb, cc,
                         led[9], led[8], led[7:0]);
            end else
                $display("ok   simd mode=%b A=%h B=%h c0=%b -> c8=%b c4=%b S=%h", mm, aa, bb, cc,
                         led[9], led[8], led[7:0]);
        end
    endtask

    initial begin
        $dumpfile("sim/tb_boolean_top.vcd");
        $dumpvars(0, tb_boolean_top);
        repeat (10) @(posedge clk);
        // ---- manual, SIMD8, mode 0 ----
        sw = {8'h01, 8'hFF}; check_simd(8'hFF, 8'h01, 0, 0);
        btn[0] = 1; repeat (20) @(posedge clk);          // c0 held
        sw = {8'h00, 8'hFF}; check_simd(8'hFF, 8'h00, 1, 0);
        btn[0] = 0; repeat (20) @(posedge clk);
        // ---- mode 1 ----
        press(1);
        sw = {8'h01, 8'hFF}; check_simd(8'hFF, 8'h01, 0, 1);
        sw = {8'h77, 8'h99}; check_simd(8'h99, 8'h77, 0, 1);
        press(1);                                        // back to mode 0
        check_simd(8'h99, 8'h77, 0, 0);
        // ---- CLA4 view (Part I): A = sw[3:0], B = sw[11:8] ----
        press(2);
        sw = {8'h0C, 8'h07}; repeat (4) @(posedge clk); #1;
        checks = checks + 1;
        if (led[4:0] !== 5'd19 || led[12] !== 1'b1) begin
            errors = errors + 1; $display("FAIL cla4 view: led=%b", led[4:0]);
        end else $display("ok   cla4 view 7+C -> cout,S = %b", led[4:0]);
        press(2);
        // ---- AUTO sequencer: every step, outputs two clocks after the step starts ----
        press(3);
        for (k = 0; k < 2 * 16 * 10; k = k + 1) begin   // two full passes of the 16 steps
            @(posedge clk); #1;
            if (dut.div == 3) begin       // inputs of this step are captured, outputs registered
                checks = checks + 1;
                w = ref_add(dut.rv[7:0], dut.rv[15:8], dut.rv[16], dut.rv[17]);
                if ({led[9], led[8], led[7:0]} !== w || led[10] !== dut.rv[17]) begin
                    errors = errors + 1;
                    $display("FAIL auto step %0d", dut.step);
                end
                // probe pins: c0 registered, S7 / c4 combinational, trigger at step 0
                if (p1 !== dut.rv[16] || p2 !== w[8] || p3 !== w[7] || p4 !== w[9]) begin
                    errors = errors + 1;
                    $display("FAIL probe pins step %0d", dut.step);
                end
            end
        end
        repeat (200) @(posedge clk);
        $display("auto steps checked; trigger pulses seen: %0d", trig);
        $display("TOTAL: %0d checks, %0d errors -> %s", checks, errors, errors ? "FAIL" : "PASS");
        $finish;
    end
    integer trig = 0;
    always @(posedge p0) trig = trig + 1;
endmodule

`default_nettype wire
