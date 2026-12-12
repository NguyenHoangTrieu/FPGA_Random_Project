// Test robustness (them 2026-12-12): framing error, nhieu dong lien nhau, timeout,
// glitch tren rx, reset giua dong, tran FIFO. Moi dong gui vao phai co dung 1 phan hoi.
`timescale 1ns/1ps
module tb_robust;
  reg clk = 0, rst_btn_n = 0, s1_n = 1, rx = 1;
  wire tx; wire [15:0] gpio_bin; wire [1:0] led_n;
  always #10 clk = ~clk;

  dob2bin_top #(.DB_CYC(100), .LED_CYC(1000), .TO_CYC(50_000), .FIFO_AW(FAW)) dut (
    .clk_50m(clk), .rst_btn_n(rst_btn_n), .s1_n(s1_n),
    .uart_rx(rx), .uart_tx(tx), .gpio_bin(gpio_bin), .led_n(led_n));
`ifdef SMALLFIFO
  localparam FAW = 2;
`else
  localparam FAW = 5;
`endif

  localparam real BIT = 1.0e9 / 115200.0;
  localparam real TX_BIT = 1.0e9 / 115741.0;
  integer errors = 0, ncase = 0;

  // ---- monitor TX: dem so dong Done!/Err! ----
  integer n_done = 0, n_err = 0, i;
  reg [7:0] b, first;
  reg       sol = 1;                               // start of line
  initial forever begin
    @(negedge tx);
    #(TX_BIT * 1.5);
    for (i = 0; i < 8; i = i + 1) begin b[i] = tx; #(TX_BIT); end
    if (sol) first = b;
    sol = (b == 8'h0A);
    if (b == 8'h0A) begin
      if (first == "D") n_done = n_done + 1;
      else if (first == "E") n_err = n_err + 1;
    end
  end

  task sb(input [7:0] c, input bad_stop);
    integer k;
    begin
      rx = 0; #(BIT);
      for (k = 0; k < 8; k = k + 1) begin rx = c[k]; #(BIT); end
      rx = bad_stop ? 1'b0 : 1'b1; #(BIT);
      rx = 1; if (bad_stop) #(BIT);
    end
  endtask
  task ss(input [8*16-1:0] s);
    integer k;
    for (k = 15; k >= 0; k = k - 1) if (s[k*8 +: 8] != 0) sb(s[k*8 +: 8], 0);
  endtask

  task check(input [8*40-1:0] name, input integer want_done, input integer want_err,
             input [15:0] want_gpio);
    begin
      ncase = ncase + 1;
      if (n_done !== want_done || n_err !== want_err || gpio_bin !== want_gpio) begin
        errors = errors + 1;
        $display("FAIL #%0d %0s: Done=%0d Err=%0d GPIO=%h (mong doi %0d/%0d/%h)",
                 ncase, name, n_done, n_err, gpio_bin, want_done, want_err, want_gpio);
      end else
        $display("PASS #%0d %0s: Done=%0d Err=%0d GPIO=%h", ncase, name, n_done, n_err, gpio_bin);
      n_done = 0; n_err = 0;
    end
  endtask

  initial begin
    #200 rst_btn_n = 1; #1000;
`ifndef SMALLFIFO
    // A. framing error giua dong -> ca dong Err!, GPIO giu nguyen
    ss("20/1"); sb("X", 1); ss("0\015");
    #2_000_000; check("A framing err", 0, 1, 16'h0000);

    // B. 4 dong lien nhau (paste) -> 4 phan hoi, GPIO = dong cuoi
    ss("01/01\015"); ss("02/02\015"); ss("31/04\015"); ss("03/03\015");
    #4_000_000; check("B paste 4 dong", 3, 1, 16'h012F);

    // C. timeout giua dong: "15/0" ... 3 ms ... "9\r" -> Err (timeout) + Err ("9")
    ss("15/0"); #3_000_000; ss("9\015");
    #2_000_000; check("C inter-char timeout", 0, 2, 16'h012F);

    // D. glitch 1 us tren rx (ngan hon 1/2 bit) -> khong sinh byte; dong sau van dung
    rx = 0; #1000; rx = 1; #200_000;
    ss("20/10/2004\015");
    #2_000_000; check("D glitch rx", 1, 0, 16'h07DA);

    // E. reset giua dong -> ve 0, khong phan hoi; dong sau van dung
    ss("12/1"); rst_btn_n = 0; #1000; rst_btn_n = 1; #200_000;
    check("E reset giua dong (GPIO=0)", 0, 0, 16'h0000);
    ss("12/12\015");
    #2_000_000; check("E dong sau reset", 1, 0, 16'h04BC);

    // F. break (rx = 0 trong 2 ms) -> 1 Err khi gap EOL, sau do binh thuong
    rx = 0; #2_000_000; rx = 1; #200_000;
    ss("\015");
    ss("05/09\015");
    #2_000_000; check("F break", 1, 1, 16'h01FD);

    // G. 20 dong ngan lien nhau (moi dong 6 byte, phan hoi 7 byte) -> FIFO 32 du, 20 Done
    repeat (10) begin ss("01/01\015"); ss("02/02\015"); end
    #6_000_000; check("G paste 20 dong", 20, 0, 16'h00CA);
`else
    // H. FIFO 4 byte: tran -> khong mat am tham: tong phan hoi = so dong co EOL den parser,
    //    va phai co it nhat 1 Err!, GPIO chi nhan gia tri hop le da gui
    ss("01/01\015"); ss("02/02\015"); ss("03/03\015"); ss("04/04\015");
    #5_000_000;
    ncase = ncase + 1;
    if (n_err < 1 || !(gpio_bin == 16'h0065 || gpio_bin == 16'h00CA || gpio_bin == 16'h012F || gpio_bin == 16'h0194)) begin
      errors = errors + 1; $display("FAIL #%0d H overflow: Done=%0d Err=%0d GPIO=%h", ncase, n_done, n_err, gpio_bin);
    end else $display("PASS #%0d H overflow bao Err: Done=%0d Err=%0d GPIO=%h", ncase, n_done, n_err, gpio_bin);
`endif
    if (errors == 0) $display("ROBUST PASS (%0d case)", ncase);
    else             $display("ROBUST FAIL: %0d loi / %0d case", errors, ncase);
    $finish;
  end
endmodule
