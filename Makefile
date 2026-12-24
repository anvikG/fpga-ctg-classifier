# Needs Python 3 (see requirements.txt) and Icarus Verilog. "synth" needs Yosys.
YOSYS ?= yosys

test: build sim

build:
	python3 model/build.py

sim:
	iverilog -g2005-sv -o build_sim tb/tb_ctg_top.v rtl/ctg_top.v rtl/forest.v
	vvp build_sim
	python3 scripts/check.py

evaluate:
	python3 model/evaluate.py

leakage:
	python3 model/leakage_check.py

synth:
	$(YOSYS) -q -l results/synth.log -p "read_verilog rtl/ctg_top.v rtl/forest.v; synth_xilinx -family xc7 -top ctg_top; tee -o results/utilisation.txt stat -tech xilinx"
	cat results/utilisation.txt

clean:
	rm -f build_* tb/rtl_out.txt results/synth.log

.PHONY: test build sim evaluate leakage synth clean
