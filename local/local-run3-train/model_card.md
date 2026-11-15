# Model card — Predict 'readmit_30d'

- **Mission:** `ab72e03f35a0`
- **Task:** binary_classification
- **Target:** readmit_30d
- **Primary metric:** roc_auc
- **Selected model:** gradient_boosting
- **Validation verdict:** PASS (max safe deployment level 4/4)

## Intended use

Decision support for the stated goal. Not a substitute for human judgement on high-stakes decisions.

## Performance

| Candidate | roc_auc | CV mean ± std |
|---|---|---|
| gradient_boosting | 0.6561 | 0.669 ± 0.004 |
| random_forest | 0.6305 | 0.637 ± 0.009 |
| logistic_regression | 0.6247 | 0.637 ± 0.006 |

## Training data

- Rows: 40000 train / 10000 test
- Features: 46

## Limitations & ethical considerations

- Estimated manual effort and value are heuristics pending customer calibration.

## Validation checks

- **data_sufficiency** — PASS: ~50 rows/feature suggests >= 2350 rows for 47 features.
- **target_leakage** — PASS: No feature is near-perfectly predictive of the target.
- **split_validity** — PASS: Used 'stratified_train_test' (40000 train / 10000 test rows).
- **beats_baseline** — PASS: CV roc_auc 0.669 beats the prior baseline (0.500) by more than fold noise.
- **stability** — PASS: CV roc_auc = 0.669 +/- 0.004 (stable).
- **overfitting** — PASS: Holdout and CV scores are consistent.
