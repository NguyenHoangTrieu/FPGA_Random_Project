// U7: ROM message + sequencer gui tung byte qua uart_tx.
// msg_sel = 0: "Done!\r\n" (VERBOSE=1: them "DDMM = bbbbbbbbbbbbbbbb\r\n"), 1: "Err!\r\n".
module resp_gen #(
  parameter VERBOSE = 0
) (
  input  wire        clk,
  input  wire        rst_n,
  input  wire        msg_sel,
  input  wire        send,
  input  wire [15:0] bcd,       // DDMM BCD, dung cho VERBOSE
  input  wire [15:0] bin,
  input  wire        tx_busy,
  output reg  [7:0]  tx_data,
  output reg         tx_start,
  output reg         done
);
  localparam R_IDLE = 2'd0, R_ISSUE = 2'd1, R_WAIT1 = 2'd2, R_WAITB = 2'd3;

  (* syn_encoding = "safe" *) reg [1:0] st;
  reg        sel;
  reg [4:0]  idx;
  reg [15:0] bcd_q, bin_q;

  wire [3:0] bi   = 4'd13 - idx[3:0];              // = 29 - idx: idx 14..29 -> bit 15..0
  wire [4:0] last = sel ? 5'd5 : (VERBOSE ? 5'd31 : 5'd6);

  reg [7:0] ch;
  always @* begin
    ch = 8'h00;
    if (sel) case (idx)
      5'd0: ch = "E"; 5'd1: ch = "r"; 5'd2: ch = "r"; 5'd3: ch = "!";
      5'd4: ch = 8'h0D; default: ch = 8'h0A;
    endcase else case (idx)
      5'd0: ch = "D"; 5'd1: ch = "o"; 5'd2: ch = "n"; 5'd3: ch = "e"; 5'd4: ch = "!";
      5'd5: ch = 8'h0D; 5'd6: ch = 8'h0A;
      5'd7:  ch = {4'h3, bcd_q[15:12]};
      5'd8:  ch = {4'h3, bcd_q[11:8]};
      5'd9:  ch = {4'h3, bcd_q[7:4]};
      5'd10: ch = {4'h3, bcd_q[3:0]};
      5'd11: ch = " "; 5'd12: ch = "="; 5'd13: ch = " ";
      5'd30: ch = 8'h0D; 5'd31: ch = 8'h0A;
      default: ch = bin_q[bi] ? "1" : "0";
    endcase
  end

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      st <= R_IDLE; sel <= 1'b0; idx <= 5'd0; bcd_q <= 16'd0; bin_q <= 16'd0;
      tx_data <= 8'd0; tx_start <= 1'b0; done <= 1'b0;
    end else begin
      tx_start <= 1'b0;
      done     <= 1'b0;
      case (st)
        R_IDLE:  if (send) begin
                   sel <= msg_sel; idx <= 5'd0; bcd_q <= bcd; bin_q <= bin; st <= R_ISSUE;
                 end
        R_ISSUE: if (!tx_busy) begin tx_data <= ch; tx_start <= 1'b1; st <= R_WAIT1; end
        R_WAIT1: st <= R_WAITB;                   // cho busy len 1
        R_WAITB: if (!tx_busy) begin
                   if (idx == last) begin done <= 1'b1; st <= R_IDLE; end
                   else begin idx <= idx + 5'd1; st <= R_ISSUE; end
                 end
      endcase
    end
endmodule
