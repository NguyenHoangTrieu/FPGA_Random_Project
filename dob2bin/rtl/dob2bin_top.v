// DOB2BIN top: ngay sinh DD/MM[/YYYY] qua UART -> DDMM binary 16-bit tren header P2.
module dob2bin_top #(
  parameter CLK_HZ  = 50_000_000,
  parameter BAUD    = 115_200,
  parameter VERBOSE = 0,
  parameter DB_CYC  = CLK_HZ / 100,     // 10 ms
  parameter LED_CYC = CLK_HZ / 5,       // 200 ms
  parameter TO_CYC  = CLK_HZ * 2,       // inter-char timeout 2 s
  parameter FIFO_AW = 5                 // RX FIFO 32 byte
) (
  input  wire        clk_50m,
  input  wire        rst_btn_n,
  input  wire        s1_n,
  input  wire        uart_rx,
  output wire        uart_tx,
  output reg  [15:0] gpio_bin,
  output wire [1:0]  led_n
);
  wire        rst_n, tick16;
  wire [7:0]  rx_data;
  wire        rx_valid, rx_ferr;
  wire [7:0]  pf_data;
  wire        pf_err, pf_empty, pf_rd, ready;
  wire [7:0]  day_bcd, mon_bcd;
  wire [15:0] yr_bcd, bin;
  wire        has_year, frame_done, syntax_err, date_ok;
  wire        load_en, clr, msg_sel, send, led_ok, led_err, s1_press;
  wire [7:0]  tx_data;
  wire        tx_start, tx_busy, resp_done;

  reset_sync u10 (.clk(clk_50m), .rst_btn_n(rst_btn_n), .rst_n(rst_n));

  baud_gen #(.CLK_HZ(CLK_HZ), .BAUD(BAUD)) u11 (.clk(clk_50m), .rst_n(rst_n), .tick16(tick16));

  uart_rx u1 (.clk(clk_50m), .rst_n(rst_n), .tick16(tick16), .rx(uart_rx),
              .data(rx_data), .valid(rx_valid), .frame_err(rx_ferr));

  // U13: FIFO RX. Byte loi framing duoc ghi kem co err; parser chi doc khi FSM ready.
  rx_fifo #(.AW(FIFO_AW)) u13 (.clk(clk_50m), .rst_n(rst_n),
              .wr(rx_valid | rx_ferr), .wdata(rx_data), .werr(rx_ferr),
              .rd(pf_rd), .rdata(pf_data), .rerr(pf_err), .empty(pf_empty));
  assign pf_rd = ready && !pf_empty;

  date_parser #(.TO_CYC(TO_CYC)) u2 (.clk(clk_50m), .rst_n(rst_n),
                  .rx_data(pf_data), .rx_err(pf_err), .rx_valid(pf_rd),
                  .day_bcd(day_bcd), .mon_bcd(mon_bcd), .yr_bcd(yr_bcd), .has_year(has_year),
                  .frame_done(frame_done), .syntax_err(syntax_err));

  date_validator u3 (.day_bcd(day_bcd), .mon_bcd(mon_bcd), .yr_bcd(yr_bcd), .has_year(has_year),
                     .date_ok(date_ok));

  bcd2bin u4 (.bcd({day_bcd, mon_bcd}), .bin(bin));

  ctrl_fsm u5 (.clk(clk_50m), .rst_n(rst_n), .frame_done(frame_done), .syntax_err(syntax_err),
               .date_ok(date_ok), .resp_done(resp_done), .s1_press(s1_press),
               .load_en(load_en), .clr(clr), .msg_sel(msg_sel), .send(send),
               .led_ok(led_ok), .led_err(led_err), .ready(ready));

  // U6: thanh ghi output 16-bit
  always @(posedge clk_50m or negedge rst_n)
    if (!rst_n)       gpio_bin <= 16'd0;
    else if (clr)     gpio_bin <= 16'd0;
    else if (load_en) gpio_bin <= bin;

  resp_gen #(.VERBOSE(VERBOSE)) u7 (.clk(clk_50m), .rst_n(rst_n), .msg_sel(msg_sel), .send(send),
               .bcd({day_bcd, mon_bcd}), .bin(gpio_bin), .tx_busy(tx_busy),
               .tx_data(tx_data), .tx_start(tx_start), .done(resp_done));

  uart_tx u8 (.clk(clk_50m), .rst_n(rst_n), .tick16(tick16), .data(tx_data), .start(tx_start),
              .tx(uart_tx), .busy(tx_busy));

  led_status #(.OK_CYC(LED_CYC)) u9 (.clk(clk_50m), .rst_n(rst_n), .led_ok(led_ok),
               .led_err(led_err), .clr(clr), .led_n(led_n));

  debounce #(.DB_CYC(DB_CYC)) u12 (.clk(clk_50m), .rst_n(rst_n), .btn_n(s1_n), .press(s1_press));
endmodule
