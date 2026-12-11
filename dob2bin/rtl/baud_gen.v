// U11: tick16 = clock enable 16x baud. 50 MHz / (115200*16) -> chia 27 (115 741 baud, +0.47 %).
module baud_gen #(
  parameter CLK_HZ = 50_000_000,
  parameter BAUD   = 115_200
) (
  input  wire clk,
  input  wire rst_n,
  output reg  tick16
);
  localparam DIV = CLK_HZ / (BAUD * 16);
  reg [15:0] cnt;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      cnt    <= 16'd0;
      tick16 <= 1'b0;
    end else if (cnt == DIV - 1) begin
      cnt    <= 16'd0;
      tick16 <= 1'b1;
    end else begin
      cnt    <= cnt + 16'd1;
      tick16 <= 1'b0;
    end
endmodule
