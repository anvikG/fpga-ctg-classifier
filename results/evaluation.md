5-fold cross-validation, 5 repeats, mean ± standard deviation.

| | Split by recording | Random split |
|---|---|---|
| Accuracy | 88.5% ± 0.4% | 90.1% ± 0.3% |
| Balanced accuracy | 87.2% ± 0.6% | 89.3% ± 0.4% |
| Normal recall | 89.1% ± 0.5% | 90.5% ± 0.4% |
| Suspect recall | 87.0% ± 1.1% | 88.3% ± 0.8% |
| Pathologic recall | 85.5% ± 1.9% | 89.0% ± 1.3% |

Always answering Normal would score 77.8% accuracy.

Confusion matrix, split by recording (rows are the true class, averaged over repeats):

| | Said Normal | Said Suspect | Said Pathologic |
|---|---|---|---|
| Normal | 1475 | 141 | 39 |
| Suspect | 33 | 257 | 6 |
| Pathologic | 7 | 18 | 150 |
