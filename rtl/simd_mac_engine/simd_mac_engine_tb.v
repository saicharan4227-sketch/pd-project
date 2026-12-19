// SPDX-License-Identifier: MIT
// Self-checking testbench for simd_mac_engine

`timescale 1ns / 1ps

module simd_mac_engine_tb;
    reg         clk;
    reg         rst_n;
    reg         valid_in;
    reg  [2:0]  mode_in;
    reg  [1:0]  bank_wr_addr;
    reg         bank_wr_en;
    reg  [1:0]  bank_rd_addr;
    reg  [3:0]  post_shift;
    reg  [63:0] vec_a_in;
    reg  [63:0] vec_b_in;
    reg         use_bank_b;
    reg  signed [31:0] bias_in;

    wire        valid_out;
    wire signed [31:0] result_out;
    wire        sat_flag_out;
    wire [3:0]  lane_pos_mask;
    wire        busy_out;

    integer errors;
    integer tests;

    simd_mac_engine dut (
        .clk           (clk),
        .rst_n         (rst_n),
        .valid_in      (valid_in),
        .mode_in       (mode_in),
        .bank_wr_addr  (bank_wr_addr),
        .bank_wr_en    (bank_wr_en),
        .bank_rd_addr  (bank_rd_addr),
        .post_shift    (post_shift),
        .vec_a_in      (vec_a_in),
        .vec_b_in      (vec_b_in),
        .use_bank_b    (use_bank_b),
        .bias_in       (bias_in),
        .valid_out     (valid_out),
        .result_out    (result_out),
        .sat_flag_out  (sat_flag_out),
        .lane_pos_mask (lane_pos_mask),
        .busy_out      (busy_out)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    task send_and_check;
        input [2:0] mode;
        input [63:0] va;
        input [63:0] vb;
        input signed [31:0] bias;
        input [3:0] shift;
        input use_bk;
        input [1:0] rd_addr;
        input signed [31:0] exp_res;
        input [127:0] tag;
        begin
            @(negedge clk);
            valid_in     = 1'b1;
            mode_in      = mode;
            vec_a_in     = va;
            vec_b_in     = vb;
            bias_in      = bias;
            post_shift   = shift;
            use_bank_b   = use_bk;
            bank_rd_addr = rd_addr;
            @(posedge clk);
            @(negedge clk);
            valid_in     = 1'b0;
            repeat (3) @(posedge clk);
            #1;
            tests = tests + 1;
            if (!valid_out || result_out !== exp_res) begin
                $display("FAIL [%0s]: got=%0d exp=%0d valid=%0b sat=%0b",
                         tag, result_out, exp_res, valid_out, sat_flag_out);
                errors = errors + 1;
            end
        end
    endtask

    initial begin
        errors       = 0;
        tests        = 0;
        rst_n        = 1'b0;
        valid_in     = 1'b0;
        mode_in      = 3'd0;
        bank_wr_addr = 2'd0;
        bank_wr_en   = 1'b0;
        bank_rd_addr = 2'd0;
        post_shift   = 4'd0;
        vec_a_in     = 64'd0;
        vec_b_in     = 64'd0;
        use_bank_b   = 1'b0;
        bias_in      = 32'sd0;

        repeat (4) @(posedge clk);
        rst_n = 1'b1;

        // Preload weight bank slot 1: {4, 3, 2, 1}
        @(negedge clk);
        bank_wr_en   = 1'b1;
        bank_wr_addr = 2'd1;
        vec_b_in     = {16'sd4, 16'sd3, 16'sd2, 16'sd1};
        @(posedge clk);
        @(negedge clk);
        bank_wr_en   = 1'b0;

        // MUL_SUM: 1*1 + 2*2 + 3*3 + 4*4 = 30
        send_and_check(3'd1, {16'sd4, 16'sd3, 16'sd2, 16'sd1},
                             {16'sd4, 16'sd3, 16'sd2, 16'sd1},
                             32'sd0, 4'd0, 1'b0, 2'd0, 32'sd30, "MUL_SUM");

        // MAC using weight bank slot 1: 0 + (10*1+20*2+30*3+40*4) + 5 = 305
        send_and_check(3'd0, {16'sd40, 16'sd30, 16'sd20, 16'sd10},
                             64'd0, 32'sd5, 4'd0, 1'b1, 2'd1, 32'sd305, "MAC_BANK");

        // MAC accumulate again: 305 + (1*1+1*2+1*3+1*4) = 315
        send_and_check(3'd0, {16'sd1, 16'sd1, 16'sd1, 16'sd1},
                             64'd0, 32'sd0, 4'd0, 1'b1, 2'd1, 32'sd315, "MAC_ACC2");

        // DOT_RELU negative -> clamp to 0
        send_and_check(3'd2, {16'sd5, 16'sd5, 16'sd5, 16'sd5},
                             {-16'sd2, -16'sd2, -16'sd2, -16'sd2},
                             32'sd0, 4'd0, 1'b0, 2'd0, 32'sd0, "DOT_RELU_NEG");

        // MAX_POOL: max(-50, 120, -10, 45) = 120
        send_and_check(3'd6, {16'sd45, -16'sd10, 16'sd120, -16'sd50},
                             {16'sd1, 16'sd1, 16'sd1, 16'sd1},
                             32'sd0, 4'd0, 1'b0, 2'd0, 32'sd120, "MAX_POOL");

        // ABS_SUM: |-10|+|20|+|-30|+|40| = 100
        send_and_check(3'd7, {16'sd40, -16'sd30, 16'sd20, -16'sd10},
                             {16'sd1, 16'sd1, 16'sd1, 16'sd1},
                             32'sd0, 4'd0, 1'b0, 2'd0, 32'sd100, "ABS_SUM");

        // ACC_CLR -> 0
        send_and_check(3'd3, 64'd0, 64'd0, 32'sd0, 4'd0, 1'b0, 2'd0, 32'sd0, "ACC_CLR");

        $display("simd_mac_engine_tb: %0d tests run, %0d errors", tests, errors);
        if (errors != 0) $fatal(1, "Simulation failed with %0d errors", errors);
        $finish;
    end
endmodule
