// U10: dong bo reset 2-FF. Assert bat dong bo, de-assert dong bo.
module reset_sync (
  input  wire clk,
  input  wire rst_btn_n,
  output wire rst_n
);
  reg [1:0] s;
  always @(posedge clk or negedge rst_btn_n)
    if (!rst_btn_n) s <= 2'b00;
    else            s <= {s[0], 1'b1};
  assign rst_n = s[1];
endmodule
