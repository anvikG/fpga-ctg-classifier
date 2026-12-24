#!/usr/bin/env python3
"""Compare the simulated Verilog with the Python forest, row by row."""
import sys

import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, recall_score

rtl = np.loadtxt("tb/rtl_out.txt", dtype=int)
want, y, held = np.loadtxt("tb/expected.txt", dtype=int).T
bad = int((rtl != want).sum())
print(f"{bad} mismatches between Verilog and Python in {len(want)} rows")
h = held == 1
r = recall_score(y[h], rtl[h], average=None)
print(f"Verilog on {h.sum()} held-out rows: accuracy {accuracy_score(y[h], rtl[h]):.1%}, "
      f"balanced {balanced_accuracy_score(y[h], rtl[h]):.1%}, "
      f"recall normal {r[0]:.1%} suspect {r[1]:.1%} pathologic {r[2]:.1%}")
sys.exit("FAIL" if bad else print("PASS"))
