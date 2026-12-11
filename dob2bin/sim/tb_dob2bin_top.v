// Testbench he thong: gui chuoi qua UART (baud that, co lech +-2 %), doc TX, kiem tra GPIO va LED.
`timescale 1ns/1ps
module tb_dob2bin_top;
  reg clk = 0, rst_btn_n = 0, s1_n = 1, rx = 1;
  wire tx;
  wire [15:0] gpio_bin;
  wire [1:0]  led_n;

  always #10 clk = ~clk;   // 50 MHz

`ifdef GATE
  // Netlist sau fit (simulation/questa/dob2bin.vo): tham so co dinh DB 10 ms, LED 200 ms
  localparam S1_HOLD = 15_000_000;
  dob2bin_top dut (
`else
  localparam S1_HOLD = 20_000;
  dob2bin_top #(.DB_CYC(100), .LED_CYC(150_000)) dut (
`endif
    .clk_50m(clk), .rst_btn_n(rst_btn_n), .s1_n(s1_n),
    .uart_rx(rx), .uart_tx(tx), .gpio_bin(gpio_bin), .led_n(led_n));

  real bit_ns = 1.0e9 / 115200.0;
  localparam real TX_BIT = 1.0e9 / 115741.0;   // baud that cua DUT (chia 27)

  integer errors = 0, ncase = 0;

  // ---- UART monitor tren TX ----
  reg [8*40-1:0] rx_line;
  reg            got_nl;
  reg [7:0]      b;
  integer        i;
  initial begin
    rx_line = 0; got_nl = 0;
    forever begin
      @(negedge tx);
      #(TX_BIT * 1.5);
      for (i = 0; i < 8; i = i + 1) begin b[i] = tx; #(TX_BIT); end
      if (tx !== 1'b1) $display("%t TX stop bit sai", $time);
      rx_line = {rx_line[8*39-1:0], b};
      if (b == 8'h0A) got_nl = 1;
    end
  end

  task uart_send_byte(input [7:0] c);
    integer k;
    begin
      rx = 0; #(bit_ns);
      for (k = 0; k < 8; k = k + 1) begin rx = c[k]; #(bit_ns); end
      rx = 1; #(bit_ns);
    end
  endtask

  task send_str(input [8*24-1:0] s);
    integer k;
    begin
      for (k = 23; k >= 0; k = k - 1)
        if (s[k*8 +: 8] != 0) uart_send_byte(s[k*8 +: 8]);
    end
  endtask

  // Gui mot dong, cho phan hoi, kiem tra TX + GPIO (exp_keep = 1: GPIO phai giu gia tri cu)
  task run(input [8*24-1:0] s, input [8*8-1:0] exp_resp, input exp_keep, input [15:0] exp_gpio);
    reg [15:0] before;
    reg [15:0] want;
    begin
      ncase = ncase + 1;
      before = gpio_bin;
      rx_line = 0; got_nl = 0;
      send_str(s);
      fork : wt
        wait (got_nl) disable wt;
        #3_000_000 disable wt;
      join
      #1_500_000;              // de bat phan hoi thua (neu co)
      want = exp_keep ? before : exp_gpio;
      if (rx_line !== exp_resp || gpio_bin !== want) begin
        errors = errors + 1;
        $display("FAIL #%0d \"%0s\": TX=\"%0s\" GPIO=%h (mong doi \"%0s\" GPIO=%h)",
                 ncase, s, rx_line, gpio_bin, exp_resp, want);
      end else
        $display("PASS #%0d GPIO=%h (%0d) = %b TX=%0s", ncase, gpio_bin, gpio_bin, gpio_bin,
                 exp_resp[8*8-1:16]);
    end
  endtask

  localparam [8*8-1:0] DONE = "Done!\015\012";
  localparam [8*8-1:0] ERR  = "Err!\015\012";

  initial begin
`ifndef GATE
    $dumpfile("tb_dob2bin_top.vcd");
    $dumpvars(0, tb_dob2bin_top);
`endif
    #200 rst_btn_n = 1;
    #1000;

    run("20/10/2004\015", DONE, 0, 16'h07DA);
    if (led_n[0] !== 1'b0) begin errors = errors + 1; $display("FAIL LED1 khong sang sau Done"); end
    run("01/01\015",      DONE, 0, 16'h0065);
    run("31/12/1999\015", DONE, 0, 16'h0C28);
    run("29/02/2024\015", DONE, 0, 16'h0B56);
    run("29/02/2000\015", DONE, 0, 16'h0B56);
    run("29/02/2023\015", ERR,  1, 0);
    if (led_n[1] !== 1'b0) begin errors = errors + 1; $display("FAIL LED2 khong sang sau Err"); end
    run("29/02/1900\015", ERR,  1, 0);
    run("31/04/2005\015", ERR,  1, 0);
    run("00/10\015",      ERR,  1, 0);
    run("15/13\015",      ERR,  1, 0);
    run("32/01\015",      ERR,  1, 0);
    run("2a/10\015",      ERR,  1, 0);
    run("20/10/20\015",   ERR,  1, 0);
    run("20\015",         ERR,  1, 0);
    run("20-10-2004\015\012", DONE, 0, 16'h07DA);
    if (led_n[1] !== 1'b1) begin errors = errors + 1; $display("FAIL LED2 khong tat sau Done"); end
    run("05.09\015",      DONE, 0, 16'h01FD);

    // Baud lech +-2 %
    bit_ns = 1.0e9 / (115200.0 * 1.02);
    run("31/12/1999\015", DONE, 0, 16'h0C28);
    bit_ns = 1.0e9 / (115200.0 * 0.98);
    run("20/10/2004\015", DONE, 0, 16'h07DA);
    bit_ns = 1.0e9 / 115200.0;

    // S1 clear
    s1_n = 0; #(S1_HOLD); s1_n = 1; #20_000;
    ncase = ncase + 1;
    if (gpio_bin !== 16'h0) begin errors = errors + 1; $display("FAIL S1 khong clear, GPIO=%h", gpio_bin); end
    else $display("PASS #%0d S1 clear GPIO=0", ncase);

    if (errors == 0) $display("TOP PASS (%0d case)", ncase);
    else             $display("TOP FAIL: %0d loi / %0d case", errors, ncase);
    $finish;
  end
endmodule
