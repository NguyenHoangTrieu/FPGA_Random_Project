// U5: FSM dieu khien (Moore), theo trang 3 docs/dob2bin_architecture.drawio.
// Su kien (frame_done, syntax_err, s1_press) duoc chot vao co pending nen khong bi mat khi FSM ban.
// ready = 1 chi khi IDLE va khong co su kien cho: parser chi doc FIFO luc nay, nen thanh ghi
// day/mon/yr giu nguyen suot CHECK..WAIT_TX.
module ctrl_fsm (
  input  wire clk,
  input  wire rst_n,
  input  wire frame_done,
  input  wire syntax_err,
  input  wire date_ok,
  input  wire resp_done,
  input  wire s1_press,
  output reg  load_en,
  output reg  clr,
  output reg  msg_sel,      // 0 = DONE, 1 = ERR
  output reg  send,
  output reg  led_ok,
  output reg  led_err,
  output wire ready
);
  localparam IDLE = 3'b000, CHECK = 3'b001, LOAD = 3'b010, SEND_DONE = 3'b011,
             SEND_ERR = 3'b100, WAIT_TX = 3'b101, CLEAR = 3'b110;

  (* syn_encoding = "safe" *) reg [2:0] st;
  reg [2:0] nx;
  reg       p_ok, p_err, p_s1;                    // pending

  wire take_err = (st == IDLE) && p_err;
  wire take_ok  = (st == IDLE) && !p_err && p_ok;
  wire take_s1  = (st == IDLE) && !p_err && !p_ok && p_s1;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin
      st <= IDLE; p_ok <= 1'b0; p_err <= 1'b0; p_s1 <= 1'b0;
    end else begin
      st    <= nx;
      p_ok  <= frame_done | (p_ok  & ~take_ok);
      p_err <= syntax_err | (p_err & ~take_err);
      p_s1  <= s1_press   | (p_s1  & ~take_s1);
    end

  always @* begin
    case (st)
      IDLE:      if      (take_err) nx = SEND_ERR;
                 else if (take_ok)  nx = CHECK;
                 else if (take_s1)  nx = CLEAR;
                 else               nx = IDLE;
      CHECK:     nx = date_ok ? LOAD : SEND_ERR;
      LOAD:      nx = SEND_DONE;
      SEND_DONE: nx = WAIT_TX;
      SEND_ERR:  nx = WAIT_TX;
      WAIT_TX:   nx = resp_done ? IDLE : WAIT_TX;
      CLEAR:     nx = IDLE;
      default:   nx = IDLE;   // 111
    endcase
  end

  always @* begin
    load_en = (st == LOAD);
    clr     = (st == CLEAR);
    msg_sel = (st == SEND_ERR);
    send    = (st == SEND_DONE) || (st == SEND_ERR);
    led_ok  = (st == LOAD);
    led_err = (st == SEND_ERR);
  end

  assign ready = (st == IDLE) && !p_ok && !p_err && !frame_done && !syntax_err;
endmodule
