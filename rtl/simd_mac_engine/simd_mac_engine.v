// SPDX-License-Identifier: MIT
// Stage 2 Design: simd_mac_engine
// Original 4-lane 16-bit signed SIMD Multiply-Accumulate & DSP Engine.
// Designed for RTL-to-GDSII timing closure, congestion, and PPA optimization
// studies on SkyWater 130nm (sky130hd).
//
// Pipeline Architecture (4 stages):
//   S1: Input latch, lane register bank read, control decode
//   S2: 4x signed 16x16 multipliers (primary critical-path & area block)
//   S3: Balanced reduction tree + accumulator feedback + saturating clamp
//   S4: Post-processing (ReLU / arithmetic shift / bias / rounding) + output reg

`timescale 1ns / 1ps

module simd_mac_engine (
    input  wire         clk,
    input  wire         rst_n,
    input  wire         valid_in,
    input  wire [2:0]   mode_in,       // 0:MAC, 1:MUL_SUM, 2:DOT_RELU, 3:ACC_CLR, 4:ACC_HOLD, 5:SCALE_SHIFT, 6:MAX_POOL, 7:ABS_SUM
    input  wire [1:0]   bank_wr_addr,
    input  wire         bank_wr_en,
    input  wire [1:0]   bank_rd_addr,
    input  wire [3:0]   post_shift,
    input  wire [63:0]  vec_a_in,      // 4 x signed 16-bit lanes
    input  wire [63:0]  vec_b_in,      // 4 x signed 16-bit lanes (or loaded from reg bank)
    input  wire         use_bank_b,
    input  wire signed [31:0] bias_in,
    output reg          valid_out,
    output reg  signed [31:0] result_out,
    output reg          sat_flag_out,
    output reg  [3:0]   lane_pos_mask,
    output reg          busy_out
);

    localparam [2:0] MODE_MAC         = 3'd0,
                     MODE_MUL_SUM     = 3'd1,
                     MODE_DOT_RELU    = 3'd2,
                     MODE_ACC_CLR     = 3'd3,
                     MODE_ACC_HOLD    = 3'd4,
                     MODE_SCALE_SHIFT = 3'd5,
                     MODE_MAX_POOL    = 3'd6,
                     MODE_ABS_SUM     = 3'd7;

    // 4-entry weight register bank (4 x 64-bit)
    reg [63:0] weight_bank [0:3];
    integer bi;

    // -------------------------------------------------------------------------
    // Stage 1: Input capture & operand selection
    // -------------------------------------------------------------------------
    reg               s1_valid;
    reg [2:0]         s1_mode;
    reg [3:0]         s1_shift;
    reg signed [31:0] s1_bias;
    reg signed [15:0] s1_a0, s1_a1, s1_a2, s1_a3;
    reg signed [15:0] s1_b0, s1_b1, s1_b2, s1_b3;

    wire [63:0] selected_b = use_bank_b ? weight_bank[bank_rd_addr] : vec_b_in;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            for (bi = 0; bi < 4; bi = bi + 1) begin
                weight_bank[bi] <= 64'd0;
            end
            s1_valid <= 1'b0;
            s1_mode  <= 3'd0;
            s1_shift <= 4'd0;
            s1_bias  <= 32'sd0;
            s1_a0 <= 16'sd0; s1_a1 <= 16'sd0; s1_a2 <= 16'sd0; s1_a3 <= 16'sd0;
            s1_b0 <= 16'sd0; s1_b1 <= 16'sd0; s1_b2 <= 16'sd0; s1_b3 <= 16'sd0;
        end else begin
            if (bank_wr_en) begin
                weight_bank[bank_wr_addr] <= vec_b_in;
            end
            s1_valid <= valid_in;
            s1_mode  <= mode_in;
            s1_shift <= post_shift;
            s1_bias  <= bias_in;
            s1_a0 <= $signed(vec_a_in[15:0]);
            s1_a1 <= $signed(vec_a_in[31:16]);
            s1_a2 <= $signed(vec_a_in[47:32]);
            s1_a3 <= $signed(vec_a_in[63:48]);
            s1_b0 <= $signed(selected_b[15:0]);
            s1_b1 <= $signed(selected_b[31:16]);
            s1_b2 <= $signed(selected_b[47:32]);
            s1_b3 <= $signed(selected_b[63:48]);
        end
    end

    // -------------------------------------------------------------------------
    // Stage 2: Parallel 16x16 signed multiply + lane reductions
    // -------------------------------------------------------------------------
    reg               s2_valid;
    reg [2:0]         s2_mode;
    reg [3:0]         s2_shift;
    reg signed [31:0] s2_bias;
    reg signed [31:0] s2_p0, s2_p1, s2_p2, s2_p3;
    reg [3:0]         s2_pos_mask;

    wire signed [31:0] mul0 = s1_a0 * s1_b0;
    wire signed [31:0] mul1 = s1_a1 * s1_b1;
    wire signed [31:0] mul2 = s1_a2 * s1_b2;
    wire signed [31:0] mul3 = s1_a3 * s1_b3;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s2_valid    <= 1'b0;
            s2_mode     <= 3'd0;
            s2_shift    <= 4'd0;
            s2_bias     <= 32'sd0;
            s2_p0       <= 32'sd0;
            s2_p1       <= 32'sd0;
            s2_p2       <= 32'sd0;
            s2_p3       <= 32'sd0;
            s2_pos_mask <= 4'd0;
        end else begin
            s2_valid    <= s1_valid;
            s2_mode     <= s1_mode;
            s2_shift    <= s1_shift;
            s2_bias     <= s1_bias;
            s2_p0       <= mul0;
            s2_p1       <= mul1;
            s2_p2       <= mul2;
            s2_p3       <= mul3;
            s2_pos_mask <= {~mul3[31] & (|mul3), ~mul2[31] & (|mul2),
                            ~mul1[31] & (|mul1), ~mul0[31] & (|mul0)};
        end
    end

    // -------------------------------------------------------------------------
    // Stage 3: Reduction tree, max/abs paths & 40-bit saturating accumulator
    // -------------------------------------------------------------------------
    reg               s3_valid;
    reg [2:0]         s3_mode;
    reg [3:0]         s3_shift;
    reg signed [39:0] acc_reg;
    reg signed [39:0] s3_val;
    reg [3:0]         s3_pos_mask;

    wire signed [39:0] p0_ext = {{8{s2_p0[31]}}, s2_p0};
    wire signed [39:0] p1_ext = {{8{s2_p1[31]}}, s2_p1};
    wire signed [39:0] p2_ext = {{8{s2_p2[31]}}, s2_p2};
    wire signed [39:0] p3_ext = {{8{s2_p3[31]}}, s2_p3};

    wire signed [39:0] sum_01 = p0_ext + p1_ext;
    wire signed [39:0] sum_23 = p2_ext + p3_ext;
    wire signed [39:0] dot_sum = sum_01 + sum_23;

    wire signed [39:0] abs0 = p0_ext[39] ? -p0_ext : p0_ext;
    wire signed [39:0] abs1 = p1_ext[39] ? -p1_ext : p1_ext;
    wire signed [39:0] abs2 = p2_ext[39] ? -p2_ext : p2_ext;
    wire signed [39:0] abs3 = p3_ext[39] ? -p3_ext : p3_ext;
    wire signed [39:0] abs_sum = (abs0 + abs1) + (abs2 + abs3);

    wire signed [39:0] max01 = (p0_ext >= p1_ext) ? p0_ext : p1_ext;
    wire signed [39:0] max23 = (p2_ext >= p3_ext) ? p2_ext : p3_ext;
    wire signed [39:0] max_all = (max01 >= max23) ? max01 : max23;

    wire signed [39:0] bias_ext = {{8{s2_bias[31]}}, s2_bias};
    wire signed [39:0] mac_next = acc_reg + dot_sum + bias_ext;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s3_valid    <= 1'b0;
            s3_mode     <= 3'd0;
            s3_shift    <= 4'd0;
            acc_reg     <= 40'sd0;
            s3_val      <= 40'sd0;
            s3_pos_mask <= 4'd0;
        end else begin
            s3_valid    <= s2_valid;
            s3_mode     <= s2_mode;
            s3_shift    <= s2_shift;
            s3_pos_mask <= s2_pos_mask;

            if (s2_valid) begin
                case (s2_mode)
                    MODE_MAC: begin
                        acc_reg <= mac_next;
                        s3_val  <= mac_next;
                    end
                    MODE_MUL_SUM: begin
                        s3_val  <= dot_sum + bias_ext;
                    end
                    MODE_DOT_RELU: begin
                        s3_val  <= (dot_sum + bias_ext) < 40'sd0 ? 40'sd0 : (dot_sum + bias_ext);
                    end
                    MODE_ACC_CLR: begin
                        acc_reg <= 40'sd0;
                        s3_val  <= 40'sd0;
                    end
                    MODE_ACC_HOLD: begin
                        s3_val  <= acc_reg;
                    end
                    MODE_SCALE_SHIFT: begin
                        s3_val  <= dot_sum >>> s2_shift;
                    end
                    MODE_MAX_POOL: begin
                        s3_val  <= max_all;
                    end
                    MODE_ABS_SUM: begin
                        s3_val  <= abs_sum;
                    end
                    default: begin
                        s3_val  <= dot_sum;
                    end
                endcase
            end
        end
    end

    // -------------------------------------------------------------------------
    // Stage 4: Barrel scaling, rounding, symmetric 32-bit saturation & output
    // -------------------------------------------------------------------------
    localparam signed [39:0] SAT_MAX = 40'sh00_7FFF_FFFF;
    localparam signed [39:0] SAT_MIN = 40'shFF_8000_0000;

    wire signed [39:0] round_const = (s3_shift == 4'd0) ? 40'sd0 : (40'sd1 <<< (s3_shift - 4'd1));
    wire signed [39:0] scaled_val  = (s3_mode == MODE_SCALE_SHIFT) ? s3_val
                                     : ((s3_val + round_const) >>> s3_shift);

    wire ovf_pos = (scaled_val > SAT_MAX);
    wire ovf_neg = (scaled_val < SAT_MIN);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            valid_out     <= 1'b0;
            result_out    <= 32'sd0;
            sat_flag_out  <= 1'b0;
            lane_pos_mask <= 4'd0;
            busy_out      <= 1'b0;
        end else begin
            valid_out     <= s3_valid;
            lane_pos_mask <= s3_pos_mask;
            busy_out      <= s1_valid | s2_valid | s3_valid;
            sat_flag_out  <= s3_valid & (ovf_pos | ovf_neg);
            if (ovf_pos) begin
                result_out <= 32'sh7FFF_FFFF;
            end else if (ovf_neg) begin
                result_out <= 32'sh8000_0000;
            end else begin
                result_out <= scaled_val[31:0];
            end
        end
    end

endmodule
