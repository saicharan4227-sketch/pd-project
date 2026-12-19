// SPDX-License-Identifier: MIT
// Stage 1 Design: pipelined_alu8
// Clean, original 2-stage pipelined 8-bit ALU for RTL-to-GDSII flow verification.
// Features registered operands/control, arithmetic/logic/shift ops, and status flags.

`timescale 1ns / 1ps

module pipelined_alu8 (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        valid_in,
    input  wire [7:0]  a_in,
    input  wire [7:0]  b_in,
    input  wire [3:0]  opcode_in,
    output reg         valid_out,
    output reg  [15:0] result_out,
    output reg         carry_out,
    output reg         overflow_out,
    output reg         zero_out,
    output reg         neg_out
);

    // Opcode definitions
    localparam [3:0] OP_ADD  = 4'h0,
                     OP_SUB  = 4'h1,
                     OP_MUL  = 4'h2,
                     OP_AND  = 4'h3,
                     OP_OR   = 4'h4,
                     OP_XOR  = 4'h5,
                     OP_NAND = 4'h6,
                     OP_NOR  = 4'h7,
                     OP_SHL  = 4'h8,
                     OP_SHR  = 4'h9,
                     OP_SAR  = 4'hA,
                     OP_ROL  = 4'hB,
                     OP_INC  = 4'hC,
                     OP_DEC  = 4'hD,
                     OP_CMP  = 4'hE,
                     OP_PASS = 4'hF;

    // Stage 1 pipeline registers
    reg        valid_s1;
    reg [7:0]  a_s1;
    reg [7:0]  b_s1;
    reg [3:0]  opcode_s1;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_s1  <= 1'b0;
            a_s1      <= 8'd0;
            b_s1      <= 8'd0;
            opcode_s1 <= 4'd0;
        end else begin
            valid_s1  <= valid_in;
            a_s1      <= a_in;
            b_s1      <= b_in;
            opcode_s1 <= opcode_in;
        end
    end

    // Stage 2 combinational datapath
    reg [15:0] comb_result;
    reg        comb_carry;
    reg        comb_overflow;
    reg [8:0]  add_ext;
    reg [8:0]  sub_ext;
    reg [2:0]  shamt;

    always @(*) begin
        comb_result   = 16'd0;
        comb_carry    = 1'b0;
        comb_overflow = 1'b0;
        add_ext       = {1'b0, a_s1} + {1'b0, b_s1};
        sub_ext       = {1'b0, a_s1} - {1'b0, b_s1};
        shamt         = b_s1[2:0];

        case (opcode_s1)
            OP_ADD: begin
                comb_result   = {8'd0, add_ext[7:0]};
                comb_carry    = add_ext[8];
                comb_overflow = (~(a_s1[7] ^ b_s1[7])) & (a_s1[7] ^ add_ext[7]);
            end
            OP_SUB: begin
                comb_result   = {8'd0, sub_ext[7:0]};
                comb_carry    = sub_ext[8];
                comb_overflow = (a_s1[7] ^ b_s1[7]) & (a_s1[7] ^ sub_ext[7]);
            end
            OP_MUL: begin
                comb_result   = a_s1 * b_s1;
                comb_carry    = (a_s1 * b_s1) > 16'h00FF;
            end
            OP_AND:  comb_result = {8'd0, a_s1 & b_s1};
            OP_OR:   comb_result = {8'd0, a_s1 | b_s1};
            OP_XOR:  comb_result = {8'd0, a_s1 ^ b_s1};
            OP_NAND: comb_result = {8'd0, ~(a_s1 & b_s1)};
            OP_NOR:  comb_result = {8'd0, ~(a_s1 | b_s1)};
            OP_SHL:  comb_result = {8'd0, a_s1 << shamt};
            OP_SHR:  comb_result = {8'd0, a_s1 >> shamt};
            OP_SAR:  comb_result = {{8{a_s1[7]}}, $signed(a_s1) >>> shamt};
            OP_ROL:  comb_result = {8'd0, (a_s1 << shamt) | (a_s1 >> (4'd8 - {1'b0, shamt}))};
            OP_INC: begin
                add_ext     = {1'b0, a_s1} + 9'd1;
                comb_result = {8'd0, add_ext[7:0]};
                comb_carry  = add_ext[8];
                comb_overflow = (a_s1 == 8'h7F);
            end
            OP_DEC: begin
                sub_ext     = {1'b0, a_s1} - 9'd1;
                comb_result = {8'd0, sub_ext[7:0]};
                comb_carry  = sub_ext[8];
                comb_overflow = (a_s1 == 8'h80);
            end
            OP_CMP: begin
                comb_result = (a_s1 == b_s1) ? 16'd0 :
                              (a_s1 >  b_s1) ? 16'd1 : 16'hFFFF;
            end
            OP_PASS: comb_result = {8'd0, a_s1};
            default: comb_result = 16'd0;
        endcase
    end

    // Stage 2 output registers
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_out    <= 1'b0;
            result_out   <= 16'd0;
            carry_out    <= 1'b0;
            overflow_out <= 1'b0;
            zero_out     <= 1'b0;
            neg_out      <= 1'b0;
        end else begin
            valid_out    <= valid_s1;
            result_out   <= comb_result;
            carry_out    <= comb_carry;
            overflow_out <= comb_overflow;
            zero_out     <= (comb_result == 16'd0);
            neg_out      <= comb_result[15];
        end
    end

endmodule
