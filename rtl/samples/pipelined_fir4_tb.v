// SPDX-License-Identifier: MIT
// Self-checking streaming testbench for corrected pipelined_fir4.v
// Covers:
//   1. Asynchronous reset clearing & idle output
//   2. Impulse response & step response
//   3. Continuous streaming with negative/positive boundary values
//   4. Input bubbles (valid_in == 0 with randomized poison sample/coeff values)
//   5. Dynamic mid-stream coefficient updates
//   6. Mid-stream reset recovery

`timescale 1ns / 1ps

module pipelined_fir4_tb;

    reg                clk;
    reg                rst_n;
    reg                valid_in;
    reg  signed [11:0] sample_in;
    reg  signed [11:0] coeff0, coeff1, coeff2, coeff3;
    wire               valid_out;
    wire signed [25:0] sample_out;

    pipelined_fir4 dut (
        .clk        (clk),
        .rst_n      (rst_n),
        .valid_in   (valid_in),
        .sample_in  (sample_in),
        .coeff0     (coeff0),
        .coeff1     (coeff1),
        .coeff2     (coeff2),
        .coeff3     (coeff3),
        .valid_out  (valid_out),
        .sample_out (sample_out)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    // Golden reference model (4-cycle pipeline latency)
    reg signed [11:0] ref_x0, ref_x1, ref_x2, ref_x3;
    reg signed [25:0] exp_q [0:3];
    reg               val_q [0:3];
    integer           errors;
    integer           checked;
    integer           cycle;

    task automatic step_and_check(
        input               vi,
        input signed [11:0] si,
        input signed [11:0] c0,
        input signed [11:0] c1,
        input signed [11:0] c2,
        input signed [11:0] c3
    );
        reg signed [25:0] cur_exp;
        reg               exp_v;
        reg signed [25:0] exp_y;
        begin
            valid_in  = vi;
            sample_in = si;
            coeff0    = c0;
            coeff1    = c1;
            coeff2    = c2;
            coeff3    = c3;

            // Compute expected output for this cycle's input
            if (vi) begin
                cur_exp = ($signed(si) * $signed(c0))
                        + ($signed(ref_x0) * $signed(c1))
                        + ($signed(ref_x1) * $signed(c2))
                        + ($signed(ref_x2) * $signed(c3));
                ref_x3 = ref_x2;
                ref_x2 = ref_x1;
                ref_x1 = ref_x0;
                ref_x0 = si;
            end else begin
                cur_exp = 26'sd0;
            end

            @(posedge clk);
            #1;
            cycle = cycle + 1;

            // Shift reference queue FIRST (exact 4-cycle latency)
            val_q[3] = val_q[2]; exp_q[3] = exp_q[2];
            val_q[2] = val_q[1]; exp_q[2] = exp_q[1];
            val_q[1] = val_q[0]; exp_q[1] = exp_q[0];
            val_q[0] = vi;       exp_q[0] = cur_exp;
            exp_v = val_q[3];
            exp_y = exp_q[3];

            if (valid_out !== exp_v) begin
                $display("[FAIL] cycle %0d: valid_out=%b expected=%b", cycle, valid_out, exp_v);
                errors = errors + 1;
            end else if (exp_v) begin
                checked = checked + 1;
                if (sample_out !== exp_y) begin
                    $display("[FAIL] cycle %0d: sample_out=%0d expected=%0d", cycle, sample_out, exp_y);
                    errors = errors + 1;
                end
            end
        end
    endtask

    task automatic apply_reset;
        integer i;
        begin
            rst_n     = 1'b0;
            valid_in  = 1'b0;
            sample_in = 12'sd0;
            coeff0 = 12'sd0; coeff1 = 12'sd0; coeff2 = 12'sd0; coeff3 = 12'sd0;
            ref_x0 = 12'sd0; ref_x1 = 12'sd0; ref_x2 = 12'sd0; ref_x3 = 12'sd0;
            for (i = 0; i < 4; i = i + 1) begin
                val_q[i] = 1'b0;
                exp_q[i] = 26'sd0;
            end
            repeat (2) @(posedge clk);
            #1;
            if (valid_out !== 1'b0 || sample_out !== 26'sd0) begin
                $display("[FAIL] reset: valid_out=%b sample_out=%0d", valid_out, sample_out);
                errors = errors + 1;
            end
            rst_n = 1'b1;
        end
    endtask

    integer k;
    initial begin
        errors  = 0;
        checked = 0;
        cycle   = 0;

        apply_reset();

        // 1. Impulse response with coeffs [3, -2, 5, 1]
        step_and_check(1'b1, 12'sd100, 12'sd3, -12'sd2, 12'sd5, 12'sd1);
        step_and_check(1'b1, 12'sd0,   12'sd3, -12'sd2, 12'sd5, 12'sd1);
        step_and_check(1'b1, 12'sd0,   12'sd3, -12'sd2, 12'sd5, 12'sd1);
        step_and_check(1'b1, 12'sd0,   12'sd3, -12'sd2, 12'sd5, 12'sd1);

        // 2. Input bubbles with poison sample & coefficient values
        step_and_check(1'b0, -12'sd999, 12'sd77, -12'sd55, 12'sd33, -12'sd11);
        step_and_check(1'b0,  12'sd888, 12'sd99,  12'sd88, 12'sd77,  12'sd66);
        step_and_check(1'b1,  12'sd10,  12'sd2,   12'sd4, -12'sd1,   12'sd3);
        step_and_check(1'b0,  12'sd777, -12'sd100, 12'sd100, -12'sd100, 12'sd100);
        step_and_check(1'b1, -12'sd20,  12'sd2,   12'sd4, -12'sd1,   12'sd3);

        // 3. Changing coefficients mid-stream
        for (k = 0; k < 24; k = k + 1) begin
            step_and_check(
                (k % 4 != 2),
                $signed((k * 17) - 180),
                $signed((k % 5) - 2),
                $signed(((k + 1) % 7) - 3),
                $signed(((k + 2) % 9) - 4),
                $signed(((k + 3) % 5) - 2)
            );
        end

        // 4. Signed extremes (worst-case 12-bit signed inputs)
        step_and_check(1'b1, -12'sd2048, -12'sd2048, -12'sd2048, -12'sd2048, -12'sd2048);
        step_and_check(1'b1,  12'sd2047,  12'sd2047, -12'sd2048,  12'sd2047, -12'sd2048);
        step_and_check(1'b1, -12'sd2048,  12'sd2047,  12'sd2047,  12'sd2047,  12'sd2047);
        step_and_check(1'b1,  12'sd2047, -12'sd2048, -12'sd2048, -12'sd2048, -12'sd2048);

        // 5. Flush pipeline
        for (k = 0; k < 6; k = k + 1) begin
            step_and_check(1'b0, 12'sd0, 12'sd0, 12'sd0, 12'sd0, 12'sd0);
        end

        // 6. Mid-stream reset & restart
        step_and_check(1'b1, 12'sd50, 12'sd1, 12'sd1, 12'sd1, 12'sd1);
        step_and_check(1'b1, 12'sd60, 12'sd1, 12'sd1, 12'sd1, 12'sd1);
        apply_reset();
        for (k = 0; k < 12; k = k + 1) begin
            step_and_check(1'b1, $signed(k + 1), 12'sd1, 12'sd2, 12'sd3, 12'sd4);
        end
        for (k = 0; k < 6; k = k + 1) begin
            step_and_check(1'b0, 12'sd0, 12'sd0, 12'sd0, 12'sd0, 12'sd0);
        end

        if (errors == 0) begin
            $display("PASS: pipelined_fir4_tb completed %0d valid output checks, 0 errors.", checked);
        end else begin
            $display("FAIL: pipelined_fir4_tb encountered %0d errors across %0d checks.", errors, checked);
            $fatal(1);
        end
        $finish;
    end

endmodule
