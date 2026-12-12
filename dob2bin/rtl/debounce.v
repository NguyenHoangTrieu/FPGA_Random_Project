// U12: sync + debounce nut active-low, xuat xung 1 clk khi nhan.
module debounce #(
  parameter DB_CYC = 500_000      // 10 ms @ 50 MHz
) (
  input  wire clk,
  input  wire rst_n,
  input  wire btn_n,
  output reg  press
);
  localparam CW = $clog2(DB_CYC);
  localparam [CW-1:0] LAST = DB_CYC - 1;

  reg [1:0]    sync;
  reg [CW-1:0] cnt;
  reg          stable;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      sync <= 2'b11; cnt <= {CW{1'b0}}; stable <= 1'b1; press <= 1'b0;
    end else begin
      sync  <= {sync[0], btn_n};
      press <= 1'b0;
      if (sync[1] == stable)
        cnt <= {CW{1'b0}};
      else if (cnt == LAST) begin
        cnt    <= {CW{1'b0}};
        stable <= sync[1];
        press  <= !sync[1];
      end else
        cnt <= cnt + 1'b1;
    end
endmodule
