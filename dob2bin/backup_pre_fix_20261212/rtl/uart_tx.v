// U8: UART TX 8N1, LSB truoc, line idle = 1.
module uart_tx (
  input  wire       clk,
  input  wire       rst_n,
  input  wire       tick16,
  input  wire [7:0] data,
  input  wire       start,
  output reg        tx,
  output wire       busy
);
  reg [9:0] sh;
  reg [3:0] bcnt;
  reg [3:0] tcnt;
  reg       act;
  assign busy = act;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      sh <= 10'h3FF; bcnt <= 4'd0; tcnt <= 4'd0; act <= 1'b0; tx <= 1'b1;
    end else begin
      tx <= act ? sh[0] : 1'b1;
      if (!act) begin
        if (start) begin
          sh <= {1'b1, data, 1'b0};               // stop, data, start
          bcnt <= 4'd0; tcnt <= 4'd0; act <= 1'b1;
        end
      end else if (tick16) begin
        if (tcnt == 4'd15) begin
          tcnt <= 4'd0;
          sh   <= {1'b1, sh[9:1]};
          if (bcnt == 4'd9) act <= 1'b0;
          else              bcnt <= bcnt + 4'd1;
        end else tcnt <= tcnt + 4'd1;
      end
    end
endmodule
