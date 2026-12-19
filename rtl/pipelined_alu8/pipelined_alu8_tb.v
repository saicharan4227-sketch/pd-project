// SPDX-License-Identifier: MIT
// Self-checking testbench for pipelined_alu8

`timescale 1ns / 1ps

module pipelined_alu8_tb;
    reg         clk;
    reg         rst_n;
    reg         valid_in;
    reg  [7:0]  a_in;
    reg  [7:0]  b_in;
    reg  [3:0]  opcode_in;

    wire        valid_out;
    wire [15:0] result_out;
    wire        carry_out;
    wire        overflow_out;
    wire        zero_out;
    wire        neg_out;

    integer errors;
    integer tests;

    pipelined_alu8 dut (
        .clk          (clk),
        .rst_n        (rst_n),
        .valid_in     (valid_in),
        .a_in         (a_in),
        .b_in         (b_in),
        .opcode_in    (opcode_in),
        .valid_out    (valid_out),
        .result_out   (result_out),
        .carry_out    (carry_out),
        .overflow_out (overflow_out),
        .zero_out     (zero_out),
        .neg_out      (neg_out)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    task run_vec;
        input [7:0]  a;
        input [7:0]  b;
        input [3:0]  op;
        input [15:0] exp;
        input [127:0] name;
        begin
            @(negedge clk);
            valid_in  = 1'b1;
            a_in      = a;
            b_in      = b;
            opcode_in = op;
            @(posedge clk); // S1 latch
            @(posedge clk); // S2 latch
            #1;
            tests = tests + 1;
            if (result_out !== exp || !valid_out) begin
                $display("FAIL [%0s] a=%0d b=%0d op=%0h got=%0h exp=%0h valid=%0b",
                         name, a, b, op, result_out, exp, valid_out);
                errors = errors + 1;
            end
        end
    endtask

    initial begin
        errors    = 0;
        tests     = 0;
        rst_n     = 1'b0;
        valid_in  = 1'b0;
        a_in      = 8'd0;
        b_in      = 8'd0;
        opcode_in = 4'd0;

        repeat (3) @(posedge clk);
        rst_n = 1'b1;

        run_vec(8'd100, 8'd55,  4'h0, 16'd155,   "ADD");
        run_vec(8'd200, 8'd100, 4'h0, 16'd44,    "ADD_WRAP");
        run_vec(8'd100, 8'd40,  4'h1, 16'd60,    "SUB");
        run_vec(8'd15,  8'd17,  4'h2, 16'd255,   "MUL");
        run_vec(8'hF0,  8'h3C,  4'h3, 16'h0030,  "AND");
        run_vec(8'hF0,  8'h0F,  4'h4, 16'h00FF,  "OR");
        run_vec(8'hAA,  8'h55,  4'h5, 16'h00FF,  "XOR");
        run_vec(8'hFF,  8'h0F,  4'h6, 16'h00F0,  "NAND");
        run_vec(8'hF0,  8'h00,  4'h7, 16'h000F,  "NOR");
        run_vec(8'h03,  8'd4,   4'h8, 16'h0030,  "SHL");
        run_vec(8'h80,  8'd3,   4'h9, 16'h0010,  "SHR");
        run_vec(8'h80,  8'd1,   4'hA, 16'hFFC0,  "SAR");
        run_vec(8'h81,  8'd1,   4'hB, 16'h0003,  "ROL");
        run_vec(8'd41,  8'd0,   4'hC, 16'd42,    "INC");
        run_vec(8'd42,  8'd0,   4'hD, 16'd41,    "DEC");
        run_vec(8'd50,  8'd50,  4'hE, 16'h0000,  "CMP_EQ");
        run_vec(8'd80,  8'd50,  4'hE, 16'h0001,  "CMP_GT");
        run_vec(8'd20,  8'd50,  4'hE, 16'hFFFF,  "CMP_LT");
        run_vec(8'hAB,  8'h00,  4'hF, 16'h00AB,  "PASS");

        $display("pipelined_alu8_tb: %0d tests run, %0d errors", tests, errors);
        if (errors != 0) $fatal(1, "Simulation failed with %0d errors", errors);
        $finish;
    end
endmodule
