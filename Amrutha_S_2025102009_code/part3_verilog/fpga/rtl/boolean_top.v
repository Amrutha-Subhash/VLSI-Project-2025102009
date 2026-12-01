// FPGA top for the RealDigital Boolean board (Spartan-7 XC7S50-CSGA324):
// Part I 4-bit CLA (cla4) and Part II SIMD 8-bit adder (simd8), both
// clocked at 100 MHz with input and output registers as in Fig. 1(i).
// Only switches, buttons, LEDs and the Pmod JA header are used.
//
// Inputs
//   sw[7:0]  = A        sw[15:8] = B
//   btn[0]   held  -> c0 = 1
//   btn[1]   press -> toggle SIMD_MODE                    (led[10])
//   btn[2]   press -> toggle view: SIMD8 / CLA4 (Part I)  (led[12] on = CLA4)
//   btn[3]   press -> toggle AUTO test pattern            (led[13])
// LEDs
//   SIMD8 view: led[7:0] = S, led[8] = c4, led[9] = c8
//   CLA4 view : led[3:0] = S, led[4] = cout     (A = sw[3:0], B = sw[11:8])
//   led[10] = mode, led[11] = c0, led[12] = CLA4 view, led[13] = AUTO
// Pmod JA (oscilloscope)
//   JA[0] = trigger (once per 16-step pattern)   JA[1] = c0 (registered)
//   JA[2] = c4    JA[3] = S7 (S3 in CLA4 view)   JA[4] = c8 (cout in CLA4 view)
//   JA[5] = S3    JA[6] = mode (registered)      JA[7] = 0
//   JA[2..5] are the adder outputs before the output registers, so the scope
//   shows the FPGA's own delay from c0 to the sum.
// Amrutha S, 2025102009
`timescale 1ns/1ps

module boolean_top #(parameter integer STEP_DIV = 100,   // AUTO: 1 us per step
                     parameter integer BTN_BIT  = 19)    // buttons sampled every 2^19 clocks (5 ms)
(
    input  wire        clk,            // 100 MHz
    input  wire [15:0] sw,
    input  wire [3:0]  btn,
    output wire [15:0] led,
    output wire [7:0]  JA
);
    // ---------------- buttons: sample slowly, act on the rising edge ----------------
    reg [BTN_BIT:0] cnt = 0;
    reg [3:0] b_now = 0, b_old = 0;
    reg mode_m = 0, view_cla4 = 0, auto = 0;
    always @(posedge clk) begin
        cnt <= cnt + 1'b1;
        if (cnt == 0) begin                       // one sample every 5 ms = debounce
            b_old <= b_now;
            b_now <= btn;
            if (b_now[1] && !b_old[1]) mode_m    <= ~mode_m;
            if (b_now[2] && !b_old[2]) view_cla4 <= ~view_cla4;
            if (b_now[3] && !b_old[3]) auto      <= ~auto;
        end
    end

    // ---------------- AUTO test pattern: 16 steps, 1 us each ----------------
    reg [7:0] div = 0;
    reg [3:0] step = 0;
    always @(posedge clk) begin
        if (div == STEP_DIV - 1) begin
            div  <= 0;
            step <= step + 1'b1;
        end else
            div <= div + 1'b1;
    end

    reg [17:0] rv;                                // {mode, c0, B, A}
    always @(*) begin
        case (step)
            // Part II critical vector, mode 0: A=FF B=00, c0 toggles
            0:  rv = {1'b0, 1'b0, 8'h00, 8'hFF};
            1:  rv = {1'b0, 1'b1, 8'h00, 8'hFF};
            2:  rv = {1'b0, 1'b0, 8'h00, 8'hFF};
            3:  rv = {1'b0, 1'b1, 8'h00, 8'hFF};
            // same vector in mode 1: S7 and c8 must stay quiet
            4:  rv = {1'b1, 1'b0, 8'h00, 8'hFF};
            5:  rv = {1'b1, 1'b1, 8'h00, 8'hFF};
            6:  rv = {1'b1, 1'b0, 8'h00, 8'hFF};
            7:  rv = {1'b1, 1'b1, 8'h00, 8'hFF};
            // reconfiguration: A=FF B=01, mode 0/1/0/1
            8:  rv = {1'b0, 1'b0, 8'h01, 8'hFF};
            9:  rv = {1'b1, 1'b0, 8'h01, 8'hFF};
            10: rv = {1'b0, 1'b0, 8'h01, 8'hFF};
            11: rv = {1'b1, 1'b0, 8'h01, 8'hFF};
            // mixed operands
            12: rv = {1'b0, 1'b1, 8'h77, 8'h99};
            13: rv = {1'b1, 1'b1, 8'h77, 8'h99};
            14: rv = {1'b0, 1'b0, 8'h34, 8'h12};
            default: rv = {1'b1, 1'b0, 8'h88, 8'h88};
        endcase
    end

    // ---------------- operand selection ----------------
    wire [7:0] a    = auto ? rv[7:0]  : sw[7:0];
    wire [7:0] b    = auto ? rv[15:8] : sw[15:8];
    wire       c0   = auto ? rv[16]   : btn[0];
    wire       mode = auto ? rv[17]   : mode_m;

    // ---------------- input registers -> adders -> output registers ----------------
    (* dont_touch = "true" *) reg [7:0] qa = 0, qb = 0;
    (* dont_touch = "true" *) reg       qc = 0, qm = 0;
    always @(posedge clk) begin
        qa <= a; qb <= b; qc <= c0; qm <= mode;
    end

    wire [7:0] sd8;  wire c4d, c8d;
    simd8 u_simd (.a(qa), .b(qb), .c0(qc), .simd_mode(qm), .s(sd8), .c4(c4d), .c8(c8d));
    wire [3:0] sd4;  wire co4d;
    cla4  u_cla4 (.a(qa[3:0]), .b(qb[3:0]), .c0(qc), .s(sd4), .c4(co4d));

    reg [7:0] s8 = 0;  reg c4_8 = 0, c8_8 = 0;
    reg [3:0] s4 = 0;  reg co4 = 0;
    always @(posedge clk) begin
        s8 <= sd8; c4_8 <= c4d; c8_8 <= c8d;
        s4 <= sd4; co4  <= co4d;
    end

    // ---------------- LEDs ----------------
    assign led[7:0]   = view_cla4 ? {3'b000, co4, s4} : s8;
    assign led[8]     = view_cla4 ? 1'b0 : c4_8;
    assign led[9]     = view_cla4 ? 1'b0 : c8_8;
    assign led[10]    = mode;
    assign led[11]    = c0;
    assign led[12]    = view_cla4;
    assign led[13]    = auto;
    assign led[15:14] = 2'b00;

    // ---------------- Pmod JA (oscilloscope) ----------------
    assign JA[0] = (step == 4'd0) && (div < STEP_DIV / 2);
    assign JA[1] = qc;
    assign JA[2] = view_cla4 ? co4d   : c4d;
    assign JA[3] = view_cla4 ? sd4[3] : sd8[7];
    assign JA[4] = view_cla4 ? co4d   : c8d;
    assign JA[5] = sd8[3];
    assign JA[6] = qm;
    assign JA[7] = 1'b0;
endmodule
