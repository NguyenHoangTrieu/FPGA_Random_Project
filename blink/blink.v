// Nhay 2 LED luan phien o ~1.5 Hz. clk = 50 MHz. LED active-low (0 = sang).
module blink(input clk, output [1:0] led);
  reg [24:0] cnt = 0;
  always @(posedge clk) cnt <= cnt + 1'b1;
  assign led = {~cnt[24], cnt[24]};
endmodule
