// U11: tick16 = clock enable 16x baud. 50 MHz / (115200*16) -> chia 27 (115 741 baud, +0.47 %).
module baud_gen #(
  parameter CLK_HZ = 50_000_000,
  parameter BAUD   = 115_200
) (
  input  wire clk,
  input  wire rst_n,
  output reg  tick16
);
  localparam DIV = (CLK_HZ + BAUD * 8) / (BAUD * 16);   // lam tron
  localparam CW  = $clog2(DIV);
  localparam integer  LASTI = DIV - 1;
  localparam [CW-1:0] LAST  = LASTI[CW-1:0];

  // synthesis translate_off
  initial begin : chk
    integer err_ppm;
    err_ppm = (CLK_HZ / (DIV * 16) - BAUD) * 1000 / BAUD * 1000;
    if (err_ppm > 20000 || err_ppm < -20000)
      $display("ERROR baud_gen: sai so baud %0d ppm > 2 %%", err_ppm);
  end
  // synthesis translate_on

  reg [CW-1:0] cnt;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      cnt    <= {CW{1'b0}};
      tick16 <= 1'b0;
    end else if (cnt == LAST) begin
      cnt    <= {CW{1'b0}};
      tick16 <= 1'b1;
    end else begin
      cnt    <= cnt + 1'b1;
      tick16 <= 1'b0;
    end
endmodule
