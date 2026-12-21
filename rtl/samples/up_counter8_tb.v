// SPDX-License-Identifier: MIT
// Self-checking RTL testbench for up_counter8 (Icarus Verilog 12.0 + VCD output)
`timescale 1ns/1ps
module up_counter8_tb;
    reg        clk;
    reg        rst;
    wire [7:0] count;
    integer    errors;
    integer    i;

    up_counter8 dut (
        .clk(clk),
        .rst(rst),
        .count(count)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        $dumpfile("sim.vcd");
        $dumpvars(0, up_counter8_tb);
        errors = 0;
        rst = 1'b1;
        repeat (2) @(posedge clk);
        #1;
        if (count !== 8'd0) begin
            $display("FAIL: reset expected 0, got %0d", count);
            errors = errors + 1;
        end
        rst = 1'b0;
        for (i = 1; i <= 260; i = i + 1) begin
            @(posedge clk);
            #1;
            if (count !== (i & 8'hFF)) begin
                $display("FAIL: cycle %0d expected %0d, got %0d", i, (i & 8'hFF), count);
                errors = errors + 1;
            end
        end
        rst = 1'b1;
        @(posedge clk);
        #1;
        if (count !== 8'd0) begin
            $display("FAIL: mid-run reset expected 0, got %0d", count);
            errors = errors + 1;
        end
        if (errors == 0) begin
            $display("PASS: up_counter8 verified across 260 count cycles + reset + wraparound.");
        end else begin
            $display("FAIL: up_counter8 had %0d error(s).", errors);
            $fatal(1);
        end
        $finish;
    end
endmodule
