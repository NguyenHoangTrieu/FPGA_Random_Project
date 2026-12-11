# Mo phong bang Icarus Verilog. IVERILOG/VVP co the tro toi ban giai nen (xem README trong HANDOFF).
IVERILOG ?= iverilog
VVP      ?= vvp
RTL := $(wildcard ../rtl/*.v)

QUARTUS ?= ../../../intelFPGA_lite/23.1std/quartus
NETLIST := ../simulation/questa/dob2bin.vo

all: units top

units: $(RTL) tb_units.v
	$(IVERILOG) -g2005 -o tb_units.vvp tb_units.v $(RTL)
	$(VVP) -n tb_units.vvp

top: $(RTL) tb_dob2bin_top.v
	$(IVERILOG) -g2005 -o tb_dob2bin_top.vvp tb_dob2bin_top.v $(RTL)
	$(VVP) -n tb_dob2bin_top.vvp

# Mo phong gate-level netlist sau fit (chay quartus_eda truoc, xem README)
ATOMS   := ../simulation/cycloneive_atoms_nopll.v

$(ATOMS): $(QUARTUS)/eda/sim_lib/cycloneive_atoms.v strip_pll.py
	python3 strip_pll.py $< $@

gate: $(NETLIST) $(ATOMS) tb_dob2bin_top.v
	$(IVERILOG) -g2005 -DGATE -o tb_gate.vvp tb_dob2bin_top.v $(NETLIST) $(QUARTUS)/eda/sim_lib/altera_primitives.v $(ATOMS)
	$(VVP) -n tb_gate.vvp

wave: top
	gtkwave tb_dob2bin_top.vcd &

clean:
	rm -f *.vvp *.vcd
.PHONY: all units top gate wave clean
