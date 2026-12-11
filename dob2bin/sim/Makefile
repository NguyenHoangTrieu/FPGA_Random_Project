# Mo phong bang Icarus Verilog. IVERILOG/VVP co the tro toi ban giai nen (xem README trong HANDOFF).
IVERILOG ?= iverilog
VVP      ?= vvp
RTL := $(wildcard ../rtl/*.v)

all: units top

units: $(RTL) tb_units.v
	$(IVERILOG) -g2005 -o tb_units.vvp tb_units.v $(RTL)
	$(VVP) -n tb_units.vvp

top: $(RTL) tb_dob2bin_top.v
	$(IVERILOG) -g2005 -o tb_dob2bin_top.vvp tb_dob2bin_top.v $(RTL)
	$(VVP) -n tb_dob2bin_top.vvp

wave: top
	gtkwave tb_dob2bin_top.vcd &

clean:
	rm -f *.vvp *.vcd
.PHONY: all units top wave clean
