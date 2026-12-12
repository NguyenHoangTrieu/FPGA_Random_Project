// U13: FIFO byte RX (show-ahead). Moi entry = {err, data}. Khi day ma van co byte moi:
// bo byte do va danh dau err cho byte ke tiep duoc ghi, de dong chua byte bi mat tra Err!.
module rx_fifo #(
  parameter AW = 5                                // 2^AW entry
) (
  input  wire       clk,
  input  wire       rst_n,
  input  wire       wr,
  input  wire [7:0] wdata,
  input  wire       werr,
  input  wire       rd,
  output wire [7:0] rdata,
  output wire       rerr,
  output wire       empty
);
  reg [8:0]  mem [0:(1<<AW)-1];
  reg [AW:0] wp, rp;
  reg        lost;
  wire       full = (wp[AW] != rp[AW]) && (wp[AW-1:0] == rp[AW-1:0]);
  assign empty = (wp == rp);
  assign {rerr, rdata} = mem[rp[AW-1:0]];

  always @(posedge clk) if (wr && !full) mem[wp[AW-1:0]] <= {werr | lost, wdata};

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      wp <= {(AW+1){1'b0}}; rp <= {(AW+1){1'b0}}; lost <= 1'b0;
    end else begin
      if (wr) begin
        if (full) lost <= 1'b1;
        else begin wp <= wp + 1'b1; lost <= 1'b0; end
      end
      if (rd && !empty) rp <= rp + 1'b1;
    end
endmodule
