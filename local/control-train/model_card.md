# Model card — Predict 'Test Results'

- **Mission:** `977db8e4751b`
- **Task:** multiclass_classification
- **Target:** Test Results
- **Primary metric:** f1_macro
- **Selected model:** random_forest
- **Validation verdict:** PASS (max safe deployment level 4/4)

## Intended use

Decision support for the stated goal. Not a substitute for human judgement on high-stakes decisions.

## Performance

| Candidate | f1_macro | CV mean ± std |
|---|---|---|
| random_forest | 0.4121 | 0.402 ± 0.008 |
| gradient_boosting | 0.2690 | 0.281 ± 0.025 |
| logistic_regression | 0.2313 | 0.266 ± 0.025 |

## Training data

- Rows: 43972 train / 10994 test
- Features: 14

## Limitations & ethical considerations

- Estimated manual effort and value are heuristics pending customer calibration.

## Validation checks

- **data_sufficiency** — PASS: ~50 rows/feature suggests >= 700 rows for 14 features.
- **target_leakage** — PASS: No feature is near-perfectly predictive of the target.
- **split_validity** — PASS: Used 'stratified_train_test' (43972 train / 10994 test rows).
- **beats_baseline** — PASS: CV f1_macro 0.402 beats the most_frequent baseline (0.167) by more than fold noise.
- **stability** — PASS: CV f1_macro = 0.402 +/- 0.008 (stable).
- **overfitting** — PASS: Holdout and CV scores are consistent.
