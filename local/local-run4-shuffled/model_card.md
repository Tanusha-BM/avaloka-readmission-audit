# Model card — Predict 'readmit_30d'

- **Mission:** `6273dee9b7d5`
- **Task:** binary_classification
- **Target:** readmit_30d
- **Primary metric:** roc_auc
- **Selected model:** random_forest
- **Validation verdict:** FAIL (max safe deployment level 1/4)

## Intended use

Decision support for the stated goal. Not a substitute for human judgement on high-stakes decisions.

## Performance

| Candidate | roc_auc | CV mean ± std |
|---|---|---|
| random_forest | 0.5107 | 0.506 ± 0.006 |
| logistic_regression | 0.5106 | 0.511 ± 0.007 |
| gradient_boosting | 0.5060 | 0.509 ± 0.005 |

## Training data

- Rows: 40000 train / 10000 test
- Features: 46

## Limitations & ethical considerations

- Estimated manual effort and value are heuristics pending customer calibration.

## Validation checks

- **data_sufficiency** — PASS: ~50 rows/feature suggests >= 2350 rows for 47 features.
- **target_leakage** — PASS: No feature is near-perfectly predictive of the target.
- **split_validity** — PASS: Used 'stratified_train_test' (40000 train / 10000 test rows).
- **beats_baseline** — FAIL: CV roc_auc 0.506 does not beat the prior baseline (0.500). The model has found nothing the baseline had not.
- **stability** — PASS: CV roc_auc = 0.506 +/- 0.006 (stable).
- **overfitting** — PASS: Holdout and CV scores are consistent.
