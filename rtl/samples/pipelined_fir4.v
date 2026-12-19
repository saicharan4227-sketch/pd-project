// SPDX-License-Identifier: MIT
// Sample New RTL Input: pipelined_fir4
// Original 4-tap signed pipelined FIR filter for testing the reusable
// "New Design & Run Optimization" cloud RTL-to-GDSII workflow.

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

    reg signed [11:0] x0, x1, x2, x3;
    reg               v1, v2;
    reg signed [23:0] p0, p1, p2, p3;
    reg signed [24:0] s01, s23;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            x0 <= 12'sd0; x1 <= 12'sd0; x2 <= 12'sd0; x3 <= 12'sd0;
            v1 <= 1'b0;   v2 <= 1'b0;
            p0 <= 24'sd0; p1 <= 24'sd0; p2 <= 24'sd0; p3 <= 24'sd0;
            s01 <= 25'sd0; s23 <= 25'sd0;
            valid_out  <= 1'b0;
            sample_out <= 26'sd0;
        end else begin
            // Shift register & valid pipeline
            x0 <= sample_in;
            x1 <= x0;
            x2 <= x1;
            x3 <= x2;
            v1 <= valid_in;

            // Tap multiplications
            p0 <= x0 * coeff0;
            p1 <= x1 * coeff1;
            p2 <= x2 * coeff2;
            p3 <= x3 * coeff3;
            v2 <= v1;

            // Balanced adder tree
            s01 <= p0 + p1;
            s23 <= p2 + p3;
            valid_out  <= v2;
            sample_out <= s01 + s23;
        end
    end

endmodule
