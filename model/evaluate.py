#!/usr/bin/env python3
"""Cross-validate the hardware forest two ways and write results/evaluation.md.

Random folds mix segments of one recording between train and test, which
flatters the score. Folds by recording measure what happens on a new recording.
"""
import numpy as np
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, recall_score
from sklearn.model_selection import StratifiedKFold

import forest as f

REPEATS = 5
x, y, rec = f.load()


def run(folds):
    rows, cm = [], np.zeros((3, 3))
    for seed in range(REPEATS):
        p = np.zeros_like(y)
        for a, b in folds(seed):
            p[b] = f.predict(f.export(f.fit(x[a], y[a], seed)), x[b])
        rows.append([accuracy_score(y, p), balanced_accuracy_score(y, p),
                     *recall_score(y, p, average=None)])
        cm += confusion_matrix(y, p) / REPEATS
    return np.array(rows), cm


rand, _ = run(lambda s: StratifiedKFold(5, shuffle=True, random_state=s).split(x, y))
group, cm = run(lambda s: f.recording_folds(x, y, rec, s))

names = ["Accuracy", "Balanced accuracy"] + [f"{c} recall" for c in f.CLASSES]
out = [f"5-fold cross-validation, {REPEATS} repeats, mean ± standard deviation.", "",
       "| | Split by recording | Random split |", "|---|---|---|"]
for i, n in enumerate(names):
    out.append(f"| {n} | {group[:, i].mean():.1%} ± {group[:, i].std():.1%} "
               f"| {rand[:, i].mean():.1%} ± {rand[:, i].std():.1%} |")
out += ["", f"Always answering Normal would score {(y == 0).mean():.1%} accuracy.", "",
        "Confusion matrix, split by recording (rows are the true class, averaged over repeats):", "",
        "| | " + " | ".join(f"Said {c}" for c in f.CLASSES) + " |", "|---|---|---|---|"]
for c, r in zip(f.CLASSES, cm):
    out.append(f"| {c} | " + " | ".join(f"{v:.0f}" for v in r) + " |")
text = "\n".join(out) + "\n"
open("results/evaluation.md", "w").write(text)
print(text)
