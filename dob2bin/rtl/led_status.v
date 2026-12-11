// U9: LED1 sang ~200 ms moi lan Done. LED2 sang sau loi, tat o lan Done ke tiep (hoac khi S1 clear).
module led_status #(
  parameter OK_CYC = 10_000_000
) (
  input  wire       clk,
  input  wire       rst_n,
  input  wire       led_ok,
  input  wire       led_err,
  input  wire       clr,
  output wire [1:0] led_n
);
  reg [23:0] cnt;
  reg        err_on;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      cnt <= 24'd0; err_on <= 1'b0;
    end else begin
      if (led_ok)              cnt <= OK_CYC[23:0];
      else if (cnt != 24'd0)   cnt <= cnt - 24'd1;
      if (led_err)             err_on <= 1'b1;
      else if (led_ok || clr)  err_on <= 1'b0;
    end

  assign led_n = {~err_on, ~(cnt != 24'd0)};   // active-low
endmodule
