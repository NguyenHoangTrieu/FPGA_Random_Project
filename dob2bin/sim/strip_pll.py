"""Bo module cycloneive_pll khoi cycloneive_atoms.v (iverilog khong elaborate duoc, design khong dung PLL)."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="latin-1").read()
text = re.sub(r"^module cycloneive_pll\b.*?^endmodule\b", "", text, count=1, flags=re.S | re.M)
open(dst, "w", encoding="latin-1").write(text)
