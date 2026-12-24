# Foetal distress classifier on an FPGA

A random forest that reads 21 cardiotocography (CTG) features and answers *normal*, *suspect* or *pathologic* **in one clock cycle**. All 31 trees are built as parallel logic, with no processor and no memory lookups.

Python trains the forest and writes the Verilog. A testbench then checks the Verilog against the Python model on every row of the dataset.

> A learning project, not a medical device.

## Results

| | Split by recording | Random split |
|---|---|---|
| Accuracy | **88.5%** ± 0.4% | 90.1% ± 0.3% |
| Balanced accuracy | **87.2%** ± 0.6% | 89.3% ± 0.4% |
| Pathologic recall | **85.5%** ± 1.9% | 89.0% ± 1.3% |

*5-fold cross-validation, 5 repeats, using the same integer trees and voting as the hardware.*

- **Serious misses are rare:** about 7 of 176 pathologic segments (4%) are called normal. The other errors are called suspect.
- **Accuracy alone misleads here:** always answering "normal" would score 77.8%.
- **Hardware matches software:** 0 mismatches in 2,126 rows.

| FPGA resource (Yosys, Xilinx 7-series) | Used | Share of an XC7S15 |
|---|---|---|
| LUTs | 1,108 | 14% |
| Flip-flops | 192 | 1% |
| DSP slices, block RAM | 0 | 0% |

## Why not 98%?

Scores near 98% are easy to reach on this dataset by accident. `make leakage` shows how, using 100 full-size trees:

| Inputs | Split | Accuracy |
|---|---|---|
| 21 features + `CLASS` | Random | 98.1% |
| 21 features | Random | 94.7% |
| 21 features | By recording | 91.4% |

- **`CLASS` is not a measurement.** It is a second diagnosis by the same experts, so using it as an input gives the answer away.
- **Rows are not independent.** The 2,126 rows are segments of only 352 recordings. A random split puts parts of the same recording in both train and test.

The hardware forest gives up another 3 points of accuracy to stay small and to weight the rare classes more heavily. In return, its balanced accuracy is higher than the full-size forest's (87.2% against 83.1%).

## How it works

```
21 features -> 416 comparators -> 31 trees -> vote count -> class
   (9 bits)      (shared)         (parallel)   (ties go to the more serious class)
```

- **Integer inputs.** Features are scaled to 9-bit whole numbers, so every tree node is a small comparator.
- **Shared comparators.** Identical comparisons in different trees are built once.
- **Small trees.** 31 trees, at most 7 levels deep.

To use `ctg_top`, write the 21 features one per clock, pulse `start`, and read the answer on the next clock.

## Run it

```
pip install -r requirements.txt
make test        # train, generate Verilog, simulate, compare
make evaluate    # cross-validation tables
make leakage     # the 98% demonstration
make synth       # resource count (needs Yosys)
```

`make test` needs Icarus Verilog. If you installed Yosys with `pip install yowasp-yosys`, use `make synth YOSYS=yowasp-yosys`.

| Path | Contents |
|---|---|
| `model/forest.py` | Feature scaling, training, voting and splits |
| `model/build.py` | Trains the final forest and writes `rtl/forest.v` |
| `rtl/forest.v` | Generated forest, purely combinational |
| `rtl/ctg_top.v` | Registered wrapper |
| `scripts/check.py` | Verilog against Python, row by row |

## Limitations

- Tested in simulation and synthesis. Clock speed after place and route has not been measured, and there is no constraints file yet.
- The features come from the dataset. Extracting them from a live heart-rate signal is not included.
- Splits are by recording file. The dataset does not say whether two files share a patient.

## Data

`data/ctg.csv` comes from the [UCI Cardiotocography dataset](https://doi.org/10.24432/C51S4N) (D. Campos and J. Bernardes, 2000), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: kept the 21 features, segment times and labels, and replaced file names with recording numbers.
