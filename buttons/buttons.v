// LED1 theo S1, LED2 theo S2. Nut co pull-up (nhan = 0), LED active-low (0 = sang)
// => nhan nut nao thi LED tuong ung sang.
module buttons(input s1, input s2, output [1:0] led);
  assign led = {s2, s1};
endmodule
