// U1: UART RX 8N1, oversample 16x, lay mau giua bit, bao loi stop bit.
module uart_rx (
  input  wire       clk,
  input  wire       rst_n,
  input  wire       tick16,
  input  wire       rx,
  output reg  [7:0] data,
  output reg        valid,
  output reg        frame_err
);
  localparam S_IDLE = 2'd0, S_START = 2'd1, S_DATA = 2'd2, S_STOP = 2'd3;

  reg [1:0] sync;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) sync <= 2'b11;
    else        sync <= {sync[0], rx};
  wire rxs = sync[1];

  reg [1:0] st;
  reg [3:0] tcnt;
  reg [2:0] bcnt;
  reg [7:0] sh;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      st <= S_IDLE; tcnt <= 4'd0; bcnt <= 3'd0; sh <= 8'd0;
      data <= 8'd0; valid <= 1'b0; frame_err <= 1'b0;
    end else begin
      valid     <= 1'b0;
      frame_err <= 1'b0;
      if (tick16) case (st)
        S_IDLE:
          if (!rxs) begin st <= S_START; tcnt <= 4'd0; end
        S_START:                                  // giua start bit: xac nhan van = 0
          if (tcnt == 4'd7) begin
            tcnt <= 4'd0; bcnt <= 3'd0;
            st   <= rxs ? S_IDLE : S_DATA;
          end else tcnt <= tcnt + 4'd1;
        S_DATA:
          if (tcnt == 4'd15) begin
            tcnt <= 4'd0;
            sh   <= {rxs, sh[7:1]};                // LSB truoc
            if (bcnt == 3'd7) st <= S_STOP;
            else              bcnt <= bcnt + 3'd1;
          end else tcnt <= tcnt + 4'd1;
        S_STOP:
          if (tcnt == 4'd15) begin
            st <= S_IDLE;
            if (rxs) begin data <= sh; valid <= 1'b1; end
            else     frame_err <= 1'b1;
          end else tcnt <= tcnt + 4'd1;
      endcase
    end
endmodule
