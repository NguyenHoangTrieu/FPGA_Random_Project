// U2: ASCII -> BCD. Cu phap: DD sep MM [sep YYYY] (CR|LF), sep = '/', '-', '.'.
// Ky tu sai hoac byte loi (rx_err: framing/overrun): bo qua toi het dong roi bao syntax_err.
// Inter-char timeout: dang giua dong ma TO_CYC clk khong co byte -> syntax_err, ve IDLE.
module date_parser #(
  parameter TO_CYC = 100_000_000                  // 2 s @ 50 MHz
) (
  input  wire        clk,
  input  wire        rst_n,
  input  wire [7:0]  rx_data,
  input  wire        rx_err,
  input  wire        rx_valid,
  output reg  [7:0]  day_bcd,
  output reg  [7:0]  mon_bcd,
  output reg  [15:0] yr_bcd,
  output reg         has_year,
  output reg         frame_done,
  output reg         syntax_err
);
  localparam P_IDLE = 4'd0,  P_D0 = 4'd1,  P_SEP1 = 4'd2, P_M1 = 4'd3,
             P_M0   = 4'd4,  P_END = 4'd5, P_Y3 = 4'd6,   P_Y2 = 4'd7,
             P_Y1   = 4'd8,  P_Y0 = 4'd9,  P_EOL = 4'd10, P_SKIP = 4'd11;
  localparam TW = $clog2(TO_CYC + 1);
  localparam [TW-1:0] TO_LAST = TO_CYC - 1;

  wire       is_dig = (rx_data >= "0") && (rx_data <= "9");
  wire [3:0] dig    = rx_data[3:0];
  wire       is_sep = (rx_data == "/") || (rx_data == "-") || (rx_data == ".");
  wire       is_eol = (rx_data == 8'h0D) || (rx_data == 8'h0A);

  (* syn_encoding = "safe" *) reg [3:0] st;
  reg [TW-1:0] to_cnt;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      st <= P_IDLE; day_bcd <= 8'd0; mon_bcd <= 8'd0; yr_bcd <= 16'd0;
      has_year <= 1'b0; frame_done <= 1'b0; syntax_err <= 1'b0; to_cnt <= {TW{1'b0}};
    end else begin
      frame_done <= 1'b0;
      syntax_err <= 1'b0;
      if (rx_valid || st == P_IDLE) to_cnt <= {TW{1'b0}};
      else                          to_cnt <= to_cnt + 1'b1;

      if (rx_valid) begin
        if (rx_err) begin
          st <= P_SKIP;
        end else if (st == P_IDLE) begin
          if (is_dig) begin day_bcd[7:4] <= dig; st <= P_D0; end
          else if (!(is_eol || rx_data == " ")) st <= P_SKIP;
        end else if (st == P_SKIP) begin
          if (is_eol) begin syntax_err <= 1'b1; st <= P_IDLE; end
        end else if (is_eol && st == P_END) begin
          has_year <= 1'b0; frame_done <= 1'b1; st <= P_IDLE;
        end else if (is_eol && st == P_EOL) begin
          has_year <= 1'b1; frame_done <= 1'b1; st <= P_IDLE;
        end else if (is_eol) begin                // dong ket thuc som
          syntax_err <= 1'b1; st <= P_IDLE;
        end else case (st)
          P_D0:   if (is_dig) begin day_bcd[3:0] <= dig;  st <= P_SEP1; end else st <= P_SKIP;
          P_SEP1: if (is_sep)                             st <= P_M1;   else st <= P_SKIP;
          P_M1:   if (is_dig) begin mon_bcd[7:4] <= dig;  st <= P_M0;   end else st <= P_SKIP;
          P_M0:   if (is_dig) begin mon_bcd[3:0] <= dig;  st <= P_END;  end else st <= P_SKIP;
          P_END:  if (is_sep)                             st <= P_Y3;   else st <= P_SKIP;
          P_Y3:   if (is_dig) begin yr_bcd[15:12] <= dig; st <= P_Y2;   end else st <= P_SKIP;
          P_Y2:   if (is_dig) begin yr_bcd[11:8]  <= dig; st <= P_Y1;   end else st <= P_SKIP;
          P_Y1:   if (is_dig) begin yr_bcd[7:4]   <= dig; st <= P_Y0;   end else st <= P_SKIP;
          P_Y0:   if (is_dig) begin yr_bcd[3:0]   <= dig; st <= P_EOL;  end else st <= P_SKIP;
          default: st <= P_SKIP;                  // P_EOL nhan ky tu khong phai CR/LF
        endcase
      end else if (st != P_IDLE && to_cnt == TO_LAST) begin
        syntax_err <= 1'b1; st <= P_IDLE;         // timeout giua dong
      end
    end
endmodule
