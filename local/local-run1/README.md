# Avaloka mission `71c1550397ba`

**Goal:** What percentage of patients were readmitted within 30 days, and which factors are most associated with it?

This bundle was produced by Avaloka as a governed *Data Mission* — an outcome, not an interaction. Economic multiplier: **11.1x** (≈21.8 manual hours compressed).

## Deliverables

- `executive_report.html` — the decision-maker summary
- `technical_report.html` — full methodology, schema, quality and validation
- `analysis.ipynb` / `analysis.py` — reproducible pipeline
- `transformed_dataset.parquet` — cleaned working dataset
- `data_quality.json`, `validation_report.json`, `planner_graph.json` — evidence
- `assumptions.yaml`, `lineage.json`, `environment.lock` — governance & reproducibility
- `goal_analysis.json` — measured answer to the stated goal

## Key findings

- encounter_id and patient_nbr: Pearson r=0.507.
- time_in_hospital and num_medications: Pearson r=0.465.
- num_procedures and num_medications: Pearson r=0.385.
- time_in_hospital and num_lab_procedures: Pearson r=0.318.
- num_lab_procedures and num_medications: Pearson r=0.269.
- Correlation alone does not establish causation.

## Limitations

- Goal-specific figures use the working sample, not every source row.
- Estimated manual effort and value are heuristics pending customer calibration.

## Reproduce

```bash
avaloka analyze diabetic_data.csv --goal 'What percentage of patients were readmitted within 30 days, and which factors are most associated with it?' --output ./reproduced-analysis
```

---
_Reproduce or adapt this mission with `avaloka`._