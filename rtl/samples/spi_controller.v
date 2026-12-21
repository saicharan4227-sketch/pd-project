// SPDX-License-Identifier: MIT
// Clean-room 8-bit SPI Master Controller (Mode 0: CPOL=0, CPHA=0)
module spi_controller (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       start,
    input  wire [7:0] tx_data,
    input  wire [3:0] clk_div,
    input  wire       miso,
    output reg        sclk,
    output reg        mosi,
    output reg        cs_n,
    output reg  [7:0] rx_data,
    output reg        busy,
    output reg        done
);
    reg [3:0] div_cnt;
    reg [3:0] bit_cnt;
    reg [7:0] tx_shift;
    reg [7:0] rx_shift;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            div_cnt  <= 4'd0;
            bit_cnt  <= 4'd0;
            tx_shift <= 8'd0;
            rx_shift <= 8'd0;
            rx_data  <= 8'd0;
            sclk     <= 1'b0;
            mosi     <= 1'b0;
            cs_n     <= 1'b1;
            busy     <= 1'b0;
            done     <= 1'b0;
        end else begin
            done <= 1'b0;
            if (!busy) begin
                sclk <= 1'b0;
                cs_n <= 1'b1;
                if (start) begin
                    busy     <= 1'b1;
                    cs_n     <= 1'b0;
                    tx_shift <= tx_data;
                    mosi     <= tx_data[7];
                    rx_shift <= 8'd0;
                    bit_cnt  <= 4'd8;
                    div_cnt  <= clk_div;
                end
            end else begin
                if (div_cnt == 4'd0) begin
                    div_cnt <= clk_div;
                    if (!sclk) begin
                        sclk     <= 1'b1;
                        rx_shift <= {rx_shift[6:0], miso};
                    end else begin
                        sclk <= 1'b0;
                        if (bit_cnt == 4'd1) begin
                            busy    <= 1'b0;
                            done    <= 1'b1;
                            cs_n    <= 1'b1;
                            rx_data <= rx_shift;
                        end else begin
                            bit_cnt  <= bit_cnt - 4'd1;
                            tx_shift <= {tx_shift[6:0], 1'b0};
                            mosi     <= tx_shift[6];
                        end
                    end
                end else begin
                    div_cnt <= div_cnt - 4'd1;
                end
            end
        end
    end
endmodule
