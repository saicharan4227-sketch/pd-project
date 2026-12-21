// SPDX-License-Identifier: MIT
// Corrected 4-tap signed pipelined FIR filter (SiliconClosure Studio v4.0)
//
// Fixes applied over v1-v3 legacy sample:
//   1. Valid pipeline alignment: 4-stage data path (x -> p -> s -> sample_out)
//      now matches 4-stage valid pipeline (v1 -> v2 -> v3 -> valid_out).
//   2. Bubble safety: x0..x3 and registered coefficients c0_r..c3_r update
//      ONLY when valid_in is asserted, so input bubbles do not corrupt tap
//      history or mix garbage samples into valid outputs.
//   3. Dynamic coefficient alignment: coeff0..coeff3 are registered alongside
//      sample_in at stage 1 so changing coefficients stay aligned with their
//      corresponding valid sample.
//   4. Explicit sign extension on adder-tree stages for clean synthesis/lint.
//
// Total latency: 4 clock cycles from (valid_in, sample_in, coeff*) to
// (valid_out, sample_out).

`timescale 1ns / 1ps

module pipelined_fir4 (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               valid_in,
    input  wire signed [11:0] sample_in,
    input  wire signed [11:0] coeff0,
    input  wire signed [11:0] coeff1,
    input  wire signed [11:0] coeff2,
    input  wire signed [11:0] coeff3,
    output reg                valid_out,
    output reg  signed [25:0] sample_out
);

    // Stage 1: Valid-gated sample shift register & aligned coefficient capture
    reg signed [11:0] x0, x1, x2, x3;
    reg signed [11:0] c0_r, c1_r, c2_r, c3_r;
    reg               v1;

    // Stage 2: Signed tap multipliers
    reg signed [23:0] p0, p1, p2, p3;
    reg               v2;

    // Stage 3: Balanced adder tree (pair sums)
    reg signed [24:0] s01, s23;
    reg               v3;

    // Explicit sign-extended intermediate wires
    wire signed [24:0] p0_ext = {p0[23], p0};
    wire signed [24:0] p1_ext = {p1[23], p1};
    wire signed [24:0] p2_ext = {p2[23], p2};
    wire signed [24:0] p3_ext = {p3[23], p3};

    wire signed [25:0] s01_ext = {s01[24], s01};
    wire signed [25:0] s23_ext = {s23[24], s23};

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            x0   <= 12'sd0; x1   <= 12'sd0; x2   <= 12'sd0; x3   <= 12'sd0;
            c0_r <= 12'sd0; c1_r <= 12'sd0; c2_r <= 12'sd0; c3_r <= 12'sd0;
            v1   <= 1'b0;
            p0   <= 24'sd0; p1   <= 24'sd0; p2   <= 24'sd0; p3   <= 24'sd0;
            v2   <= 1'b0;
            s01  <= 25'sd0; s23  <= 25'sd0;
            v3   <= 1'b0;
            valid_out  <= 1'b0;
            sample_out <= 26'sd0;
        end else begin
            // Stage 1: update tap history & coefficients ONLY on valid input
            v1 <= valid_in;
            if (valid_in) begin
                x0   <= sample_in;
                x1   <= x0;
                x2   <= x1;
                x3   <= x2;
                c0_r <= coeff0;
                c1_r <= coeff1;
                c2_r <= coeff2;
                c3_r <= coeff3;
            end

            // Stage 2: tap multiplications
            v2 <= v1;
            p0 <= x0 * c0_r;
            p1 <= x1 * c1_r;
            p2 <= x2 * c2_r;
            p3 <= x3 * c3_r;

            // Stage 3: balanced adder tree
            v3  <= v2;
            s01 <= p0_ext + p1_ext;
            s23 <= p2_ext + p3_ext;

            // Stage 4: final sum & aligned valid_out
            valid_out  <= v3;
            sample_out <= s01_ext + s23_ext;
        end
    end

endmodule
