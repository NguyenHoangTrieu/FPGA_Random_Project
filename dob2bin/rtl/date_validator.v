// U3: thang 01-12, ngay 01-days_in_month. 29/02 chi hop le khi nam nhuan hoac khong nhap nam.
module date_validator (
  input  wire [7:0]  day_bcd,
  input  wire [7:0]  mon_bcd,
  /* verilator lint_off UNUSEDSIGNAL */          // chi can bit thap cua moi digit cho %4
  input  wire [15:0] yr_bcd,
  /* verilator lint_on UNUSEDSIGNAL */
  input  wire        has_year,
  output wire        date_ok
);
  wire [6:0] day = {day_bcd[7:4], 3'b000} + {2'b00, day_bcd[7:4], 1'b0} + {3'b000, day_bcd[3:0]};
  wire [6:0] mon = {mon_bcd[7:4], 3'b000} + {2'b00, mon_bcd[7:4], 1'b0} + {3'b000, mon_bcd[3:0]};

  // yy % 4 == 0  <=>  (2*Y1 + Y0) % 4 == 0 ; chi can 2 bit thap
  wire [1:0] yy_m = {yr_bcd[4],  1'b0} + yr_bcd[1:0];
  wire [1:0] cc_m = {yr_bcd[12], 1'b0} + yr_bcd[9:8];
  wire       yy0  = (yr_bcd[7:0] == 8'h00);
  wire       leap = !has_year || (!yy0 && yy_m == 2'b00) || (yy0 && cc_m == 2'b00);

  reg [4:0] dim;
  always @* case (mon)
    7'd4, 7'd6, 7'd9, 7'd11: dim = 5'd30;
    7'd2:                    dim = leap ? 5'd29 : 5'd28;
    default:                 dim = 5'd31;
  endcase

  assign date_ok = (mon >= 7'd1) && (mon <= 7'd12) && (day >= 7'd1) && (day <= {2'b00, dim});
endmodule
