// U5: FSM dieu khien (Moore), theo trang 3 docs/dob2bin_architecture.drawio.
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
  output reg  led_err
);
  localparam IDLE = 3'b000, CHECK = 3'b001, LOAD = 3'b010, SEND_DONE = 3'b011,
             SEND_ERR = 3'b100, WAIT_TX = 3'b101, CLEAR = 3'b110;

  reg [2:0] st, nx;

  always @(posedge clk or negedge rst_n)
    if (!rst_n) st <= IDLE;
    else        st <= nx;

  always @* begin
    case (st)
      IDLE:      if      (s1_press)   nx = CLEAR;
                 else if (syntax_err) nx = SEND_ERR;
                 else if (frame_done) nx = CHECK;
                 else                 nx = IDLE;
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
endmodule
