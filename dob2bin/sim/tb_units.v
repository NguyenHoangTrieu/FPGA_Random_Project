// Unit test: bcd2bin quet 0101..3112, date_validator so voi reference model.
`timescale 1ns/1ps
module tb_units;
  reg  [15:0] bcd;
  wire [15:0] bin;
  bcd2bin dut_b (.bcd(bcd), .bin(bin));

  reg  [7:0]  day_bcd, mon_bcd;
  reg  [15:0] yr_bcd;
  reg         has_year;
  wire        ok, err;
  date_validator dut_v (.day_bcd(day_bcd), .mon_bcd(mon_bcd), .yr_bcd(yr_bcd),
                        .has_year(has_year), .date_ok(ok), .date_err(err));

  integer d, m, y, yi, hy, errors, n;
  integer years [0:9];

  function [15:0] to_bcd4(input integer v);
    to_bcd4 = ((v/1000%10) << 12) | ((v/100%10) << 8) | ((v/10%10) << 4) | (v%10);
  endfunction

  function ref_ok(input integer dd, mm, yy, h);
    integer dim; reg lp;
    begin
      lp = !h || ((yy % 4 == 0) && (yy % 100 != 0)) || (yy % 400 == 0);
      case (mm)
        4, 6, 9, 11: dim = 30;
        2:           dim = lp ? 29 : 28;
        default:     dim = 31;
      endcase
      ref_ok = (mm >= 1) && (mm <= 12) && (dd >= 1) && (dd <= dim);
    end
  endfunction

  initial begin
    errors = 0; n = 0;
    for (d = 1; d <= 31; d = d + 1)
      for (m = 1; m <= 12; m = m + 1) begin
        bcd = (to_bcd4(d) << 8) | to_bcd4(m); #1;
        n = n + 1;
        if (bin !== d*100 + m) begin
          errors = errors + 1; $display("bcd2bin FAIL %h -> %0d", bcd, bin);
        end
      end
    $display("bcd2bin: %0d case, %0d loi", n, errors);

    years[0]=2004; years[1]=2023; years[2]=2024; years[3]=2000; years[4]=1900;
    years[5]=2100; years[6]=1600; years[7]=0;    years[8]=1996; years[9]=9999;
    n = 0;
    for (hy = 0; hy <= 1; hy = hy + 1)
      for (yi = 0; yi < 10; yi = yi + 1)
        for (d = 0; d <= 39; d = d + 1)
          for (m = 0; m <= 19; m = m + 1) begin
            day_bcd = to_bcd4(d); mon_bcd = to_bcd4(m); yr_bcd = to_bcd4(years[yi]); has_year = hy;
            #1; n = n + 1;
            if (ok !== ref_ok(d, m, years[yi], hy) || err !== !ok) begin
              errors = errors + 1;
              $display("validator FAIL %0d/%0d/%0d hy=%0d ok=%b", d, m, years[yi], hy, ok);
            end
          end
    $display("date_validator: %0d case", n);
    if (errors == 0) $display("UNITS PASS"); else $display("UNITS FAIL: %0d loi", errors);
    $finish;
  end
endmodule
