// U1: UART RX 8N1, oversample 16x, vote 3 mau (tick 7/8/9) moi bit.
// frame_err: stop bit = 0 (ca break). Sau loi, cho line ve 1 roi moi nhan start moi.
module uart_rx (
  input  wire       clk,
  input  wire       rst_n,
  input  wire       tick16,
  input  wire       rx,
  output reg  [7:0] data,
  output reg        valid,
  output reg        frame_err
);
  localparam S_IDLE = 3'd0, S_START = 3'd1, S_DATA = 3'd2, S_STOP = 3'd3, S_BRK = 3'd4;

  reg [1:0] sync;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) sync <= 2'b11;
    else        sync <= {sync[0], rx};
  wire rxs = sync[1];

  (* syn_encoding = "safe" *) reg [2:0] st;
  reg [3:0] tcnt;
  reg [2:0] bcnt;
  reg [7:0] sh;
  reg       s7, s8;                               // mau tick 7, 8
  wire      maj = (s7 & s8) | (s7 & rxs) | (s8 & rxs);   // vote voi mau tick 9

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      st <= S_IDLE; tcnt <= 4'd0; bcnt <= 3'd0; sh <= 8'd0; s7 <= 1'b1; s8 <= 1'b1;
      data <= 8'd0; valid <= 1'b0; frame_err <= 1'b0;
    end else begin
      valid     <= 1'b0;
      frame_err <= 1'b0;
      if (tick16) begin
        if (tcnt == 4'd7) s7 <= rxs;
        if (tcnt == 4'd8) s8 <= rxs;
        case (st)
          S_IDLE:
            if (!rxs) begin st <= S_START; tcnt <= 4'd1; end
          S_START:                                // start bit phai vote = 0, neu khong la glitch
            if (tcnt == 4'd9 && maj) begin st <= S_IDLE; tcnt <= 4'd0; end
            else if (tcnt == 4'd15) begin st <= S_DATA; tcnt <= 4'd0; bcnt <= 3'd0; end
            else tcnt <= tcnt + 4'd1;
          S_DATA: begin
            if (tcnt == 4'd9) sh <= {maj, sh[7:1]};   // LSB truoc
            if (tcnt == 4'd15) begin
              tcnt <= 4'd0;
              if (bcnt == 3'd7) st <= S_STOP;
              else              bcnt <= bcnt + 3'd1;
            end else tcnt <= tcnt + 4'd1;
          end
          S_STOP:                                 // quyet dinh o giua stop bit de bat start ke tiep som
            if (tcnt == 4'd9) begin
              tcnt <= 4'd0;
              if (maj) begin data <= sh; valid <= 1'b1; st <= S_IDLE; end
              else     begin frame_err <= 1'b1;     st <= S_BRK;  end
            end else tcnt <= tcnt + 4'd1;
          S_BRK:
            if (rxs) st <= S_IDLE;
          default: st <= S_IDLE;
        endcase
      end
    end
endmodule
