// SPDX-License-Identifier: MIT
// Clean-room 1x3 Packet Router RTL (educational benchmark for SiliconClosure Studio 5.0)
module router_1x3 (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       pkt_valid,
    input  wire [7:0] data_in,
    output reg  [7:0] data_out_0,
    output reg  [7:0] data_out_1,
    output reg  [7:0] data_out_2,
    output reg        vld_out_0,
    output reg        vld_out_1,
    output reg        vld_out_2,
    output reg        busy,
    output reg        err_parity
);
    localparam [1:0] ST_IDLE   = 2'd0;
    localparam [1:0] ST_DECODE = 2'd1;
    localparam [1:0] ST_SEND   = 2'd2;

    reg [1:0] state;
    reg [1:0] dest_addr;
    reg [7:0] payload_reg;
    reg       parity_calc;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state       <= ST_IDLE;
            dest_addr   <= 2'd0;
            payload_reg <= 8'd0;
            parity_calc <= 1'b0;
            data_out_0  <= 8'd0;
            data_out_1  <= 8'd0;
            data_out_2  <= 8'd0;
            vld_out_0   <= 1'b0;
            vld_out_1   <= 1'b0;
            vld_out_2   <= 1'b0;
            busy        <= 1'b0;
            err_parity  <= 1'b0;
        end else begin
            vld_out_0 <= 1'b0;
            vld_out_1 <= 1'b0;
            vld_out_2 <= 1'b0;
            case (state)
                ST_IDLE: begin
                    busy <= 1'b0;
                    if (pkt_valid) begin
                        dest_addr   <= data_in[1:0];
                        payload_reg <= data_in;
                        parity_calc <= ^data_in;
                        busy        <= 1'b1;
                        state       <= ST_DECODE;
                    end
                end
                ST_DECODE: begin
                    if (pkt_valid) begin
                        payload_reg <= data_in;
                        parity_calc <= parity_calc ^ (^data_in);
                        state       <= ST_SEND;
                    end
                end
                ST_SEND: begin
                    err_parity <= parity_calc;
                    case (dest_addr)
                        2'd0: begin
                            data_out_0 <= payload_reg;
                            vld_out_0  <= 1'b1;
                        end
                        2'd1: begin
                            data_out_1 <= payload_reg;
                            vld_out_1  <= 1'b1;
                        end
                        2'd2: begin
                            data_out_2 <= payload_reg;
                            vld_out_2  <= 1'b1;
                        end
                        default: begin
                            err_parity <= 1'b1;
                        end
                    endcase
                    busy  <= 1'b0;
                    state <= ST_IDLE;
                end
                default: state <= ST_IDLE;
            endcase
        end
    end
endmodule
