#!/usr/bin/env python3
"""Show how two easy mistakes inflate accuracy on this dataset.

1. Using CLASS as an input. It is a second diagnosis by the same experts, not
   a measurement, and it nearly determines the answer.
2. Splitting at random, so segments of one recording land in train and test.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.model_selection import StratifiedKFold

import forest as f

x, y, rec = f.load()
leaky = np.c_[x, pd.read_csv("data/ctg.csv")["CLASS"]]
lines = ["100 unrestricted trees, 5-fold cross-validation.", "",
         "| Inputs | Split | Accuracy | Balanced accuracy |", "|---|---|---|---|"]
for name, data in (("21 features + CLASS", leaky), ("21 features", x)):
    for split, folds in (("Random", StratifiedKFold(5, shuffle=True, random_state=0).split(data, y)),
                         ("By recording", f.recording_folds(data, y, rec, 0))):
        p = np.zeros_like(y)
        for a, b in folds:
            p[b] = RandomForestClassifier(100, random_state=0).fit(data[a], y[a]).predict(data[b])
        lines.append(f"| {name} | {split} | {accuracy_score(y, p):.1%} | {balanced_accuracy_score(y, p):.1%} |")
text = "\n".join(lines) + "\n"
open("results/leakage.md", "w").write(text)
print(text)
