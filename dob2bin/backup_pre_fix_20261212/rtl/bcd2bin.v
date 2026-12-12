// U4: DDMM BCD -> binary. bin = D1*1000 + D0*100 + M1*10 + M0 (max 9999 < 2^14).
module bcd2bin (
  input  wire [15:0] bcd,
  output wire [15:0] bin
);
  wire [15:0] d1 = {12'd0, bcd[15:12]};
  wire [15:0] d0 = {12'd0, bcd[11:8]};
  wire [15:0] m1 = {12'd0, bcd[7:4]};
  wire [15:0] m0 = {12'd0, bcd[3:0]};
  assign bin = (d1 << 10) - (d1 << 4) - (d1 << 3)    // *1000
             + (d0 << 6)  + (d0 << 5) + (d0 << 2)    // *100
             + (m1 << 3)  + (m1 << 1)                // *10
             + m0;
endmodule
