// U12: sync + debounce nut active-low, xuat xung 1 clk khi nhan.
module debounce #(
  parameter DB_CYC = 500_000      // 10 ms @ 50 MHz
) (
  input  wire clk,
  input  wire rst_n,
  input  wire btn_n,
  output reg  press
);
  reg [1:0]  sync;
  reg [19:0] cnt;
  reg        stable;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      sync <= 2'b11; cnt <= 20'd0; stable <= 1'b1; press <= 1'b0;
    end else begin
      sync  <= {sync[0], btn_n};
      press <= 1'b0;
      if (sync[1] == stable)
        cnt <= 20'd0;
      else if (cnt == DB_CYC - 1) begin
        cnt    <= 20'd0;
        stable <= sync[1];
        press  <= !sync[1];
      end else
        cnt <= cnt + 20'd1;
    end
endmodule
