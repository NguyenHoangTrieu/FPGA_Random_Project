// U3: thang 01-12, ngay 01-days_in_month. 29/02 chi hop le khi nam nhuan hoac khong nhap nam.
module date_validator (
  input  wire [7:0]  day_bcd,
  input  wire [7:0]  mon_bcd,
  input  wire [15:0] yr_bcd,
  input  wire        has_year,
  output wire        date_ok,
  output wire        date_err
);
  wire [6:0] day = day_bcd[7:4] * 4'd10 + day_bcd[3:0];
  wire [6:0] mon = mon_bcd[7:4] * 4'd10 + mon_bcd[3:0];

  // yy % 4 == 0  <=>  (2*Y1 + Y0) % 4 == 0 ; tuong tu cho cc
  wire [4:0] yy_m = {yr_bcd[7:4], 1'b0} + yr_bcd[3:0];
  wire [4:0] cc_m = {yr_bcd[15:12], 1'b0} + yr_bcd[11:8];
  wire       yy0  = (yr_bcd[7:0] == 8'h00);
  wire       leap = !has_year || (!yy0 && yy_m[1:0] == 2'b00) || (yy0 && cc_m[1:0] == 2'b00);

  reg [4:0] dim;
  always @* case (mon)
    7'd4, 7'd6, 7'd9, 7'd11: dim = 5'd30;
    7'd2:                    dim = leap ? 5'd29 : 5'd28;
    default:                 dim = 5'd31;
  endcase

  assign date_ok  = (mon >= 7'd1) && (mon <= 7'd12) && (day >= 7'd1) && (day <= {2'b00, dim});
  assign date_err = !date_ok;
endmodule
