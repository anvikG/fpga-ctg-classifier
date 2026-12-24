"""Shared pieces: feature encoding, the forest as hardware sees it, and splits."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedGroupKFold

# Integer encoding of the 21 features: value * SCALE + OFFSET, 9 bits unsigned.
# Rates are events per 1000 seconds, matching UCI's published three decimals.
FEATURES = ["LB", "AC", "FM", "UC", "DL", "DS", "DP", "ASTV", "MSTV", "ALTV", "MLTV",
            "Width", "Min", "Max", "Nmax", "Nzeros", "Mode", "Mean", "Median",
            "Variance", "Tendency"]
RATES = {"AC", "FM", "UC", "DL", "DS", "DP"}
BITS = 9
CLASSES = ["Normal", "Suspect", "Pathologic"]

N_TREES, MAX_DEPTH, MIN_LEAF = 31, 7, 5
SEED = 0


def load(path="data/ctg.csv"):
    """Return integer features, labels (0..2) and the recording each row came from."""
    df = pd.read_csv(path)
    seconds = df["end"] - df["start"]
    cols = []
    for f in FEATURES:
        v = df[f].astype(float)
        if f in RATES:
            v = v / seconds * 1000
        elif f in ("MSTV", "MLTV"):
            v = v * 10
        elif f == "Tendency":
            v = v + 1
        cols.append(np.floor(v + 0.5).astype(int))
    x = np.stack(cols, axis=1)
    assert x.min() >= 0 and x.max() < 2**BITS
    return x, df["NSP"].to_numpy() - 1, df["recording"].to_numpy()


def fit(x, y, seed=SEED):
    return RandomForestClassifier(
        N_TREES, max_depth=MAX_DEPTH, min_samples_leaf=MIN_LEAF,
        class_weight="balanced_subsample", random_state=seed).fit(x, y)


def export(model):
    """Trees as nested lists: [feature, threshold, left, right] or a class number.

    A node goes left when x[feature] <= threshold.
    """
    def walk(t, i):
        if t.children_left[i] == -1:
            return int(np.argmax(t.value[i][0]))
        left, right = walk(t, t.children_left[i]), walk(t, t.children_right[i])
        if left == right and isinstance(left, int):
            return left  # both sides agree, so the comparison is not needed
        return [int(t.feature[i]), int(np.floor(t.threshold[i])), left, right]
    return [walk(e.tree_, 0) for e in model.estimators_]


def predict(trees, x):
    """Majority vote. Ties go to the more serious class."""
    votes = np.zeros((len(x), 3), int)
    for tree in trees:
        for r, row in enumerate(x):
            n = tree
            while not isinstance(n, int):
                n = n[2] if row[n[0]] <= n[1] else n[3]
            votes[r, n] += 1
    return 2 - np.argmax(votes[:, ::-1], axis=1)


def recording_folds(x, y, groups, seed, n=5):
    """Folds in which no recording appears on both sides."""
    return StratifiedGroupKFold(n, shuffle=True, random_state=seed).split(x, y, groups)
