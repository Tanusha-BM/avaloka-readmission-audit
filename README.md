# Audited Insight: Can You Trust an AI Data Agent With Hospital Readmission Risk?

**An independent verification of Avaloka on 101,766 diabetic hospital encounters**

Tanusha B M · B.E. Computer Science & Engineering, RNS Institute of Technology, Bengaluru
Avaloka AI Engineering Intern Hackathon · 14–15 November 2026

**Edition labels used throughout:** **[WEB]** = hosted app at app.avaloka.ai, Free plan, session of 15 Nov 2026. **[LOCAL]** = open-source Avaloka 1.6.0 on my laptop (WSL2 Ubuntu, Python 3.12.3, pandas 2.3.3, scikit-learn 1.9.1, numpy 2.5.4), runs of 14 Nov 2026. **[MINE]** = my own scripts in this repo.

---

## 1. Executive summary

I asked Avaloka a real question, then checked its answers against numbers I computed myself. The aim was not to prove the tool right or wrong, but to find out where its output can be trusted and where a human still has to look.

- **Its arithmetic is right.** I recomputed more than 20 statistics shown by Avaloka (row counts, means, medians, shares, correlations, distinct counts). All matched my own calculations.
- **Sampling is honest and accurate here.** Every chart is labelled with whether it used a sample. A 50,000-row sample reproduced the full-data readmission rate (11.17% vs 11.16%) and five correlations to within 0.005.
- **Missing-value handling is the weakest area.** [WEB] Column statistics report `weight` as 0% missing although 96.9% of it is the placeholder `?` (its written summary does warn that `weight` and `payer_code` contain `?` placeholders). It shows the diagnosis columns as numbers and ignores their letter-coded entries (2,894 in `diag_2`, 6,481 in `diag_3`) without counting them as missing; for `diag_1` its text says "across 100,100 rows", which is 101,766 minus the 1,666 non-numeric entries.
- **A PASS verdict does not mean the model is useful.** For the model it selected, [LOCAL] reported PASS and "max safe deployment level 4/4". Yet the model's accuracy (0.889) equals the accuracy of always predicting "not readmitted" (0.888), and its F1 for the readmitted group is 0.03. Avaloka printed those numbers itself; the verdict did not use them.
- **It correctly refuses to find signal in noise.** With the labels shuffled, [LOCAL] returned FAIL, "found nothing".
- **My patient-leakage hypothesis was not supported.** Keeping the same patient on both sides of the train/test split did not inflate performance for this model.
- **Reproduced a documented defect on real data and isolated its cause.** Training failed on text columns with missing values. The project's own test plan lists this as defect F1 (`docs/TEST_PLAN-CLI.md`, "fix before release"). I hit it independently on the UCI data, traced it to scikit-learn's imputer receiving a pandas `NA`, proved the cause with a change that makes the same data train, wrote a 4-line reproduction, and proposed the fix upstream as [pull request #104](https://github.com/guruvaidev/avaloka/pull/104).
- **The hosted chat assistant answered none of my four factual questions**, although the answers were visible in the page's own cards. One reply wrongly said the dataset has no `weight` column.

## 2. Question and hypotheses

**Central question:** Which numbers and conclusions produced by an AI data agent survive independent verification, using diabetic-patient readmission as the use case?

| # | Hypothesis | Result |
|---|---|---|
| H1 | A working sample reproduces the headline numbers of the full data | **Supported** (Section 6.2) |
| H2 | High accuracy can hide poor performance on the minority (readmitted) group | **Supported** (6.4) |
| H3 | A random split inflates performance versus a split that keeps each patient on one side | **Not supported** (6.5) |
| H4 | Labels shuffled into noise are reported as "no signal" | **Supported** (6.6) |

Missing-value handling, the training crash and the chat assistant were exploratory observations, not pre-planned hypotheses.

## 3. Data

UCI "Diabetes 130-US Hospitals for Years 1999–2008" (Strack et al., 2014): 101,766 hospital encounters, 50 columns. Target of interest: `readmitted` ("<30" days, ">30" days, "NO").

Modifications I made, for the model runs only (the original file was used for all other analyses):
1. `make_binary.py` / `make_binary2.py`: new binary target `readmit_30d` (1 if `readmitted` is "<30"); original `readmitted` column removed so the model cannot see the answer.
2. `make_binary2.py`: in `max_glu_serum` and `A1Cresult`, the text value `None` (which the dataset documentation uses for "test not performed") is kept as a real value, renamed `NotMeasured`. My first script, `make_binary.py`, read the CSV with pandas' default parsing, which turns the text `None` into a missing value and wrote empty cells. That, not Avaloka, created the missing values that triggered the crash in Section 6.7 (corrected on 30 Nov 2026; see Section 11).
3. `make_shuffled.py`: readmission labels randomly permuted (seed 42) for the negative control.

## 4. Method

1. **Ground truth [MINE]:** pandas calculations on the raw file (`check_key.py`, `step2.py`, `final_check.py`).
2. **Observe Avaloka** on the same file: [WEB] upload with "Skip" (data used as uploaded), Auto Insights, Column statistics, four free-text questions; [LOCAL] `avaloka analyze` and `avaloka train`.
3. **Compare** each Avaloka figure with ground truth.
4. **Stress-test:** independent model with random vs patient-grouped splits (`step7.py`, three seeds), shuffled-label control, isolation of the crash.
5. **Control run:** Avaloka's own documented training example, to confirm that training works in my environment.

## 5. Ground truth from the raw file [MINE]

| Fact | Value |
|---|---|
| Rows × columns | 101,766 × 50 |
| Unique patients (`patient_nbr`) | 71,518 (about 30% of rows are repeat encounters) |
| Duplicate rows / repeated `encounter_id` | 0 / 0 |
| `readmitted`: NO / >30 / <30 | 54,864 (53.91%) / 35,545 (34.93%) / 11,357 (11.16%) |
| `weight` equal to `?` | 98,569 (96.9%) |
| `race` equal to `?` | 2,273 (2.2%) |
| `max_glu_serum` / `A1Cresult` equal to `None` | 96,420 (94.75%) / 84,748 (83.28%) |
| Non-numeric entries in `diag_1` / `diag_2` / `diag_3` | 1,666 / 2,894 / 6,481 (letter codes such as `V07`, `E909`, plus `?`) |

## 6. Results

### 6.1 Are Avaloka's numbers correct? Yes.

| Statistic | Avaloka | Independent | Edition |
|---|---|---|---|
| Rows × columns | 101,766 × 50 | 101,766 × 50 | WEB |
| `max_glu_serum` / `A1Cresult` empty | 94.75% / 83.28% | 94.75% / 83.28% | WEB |
| `readmitted` NO / >30 / <30 | 53.9% / 34.9% / 11.2% | 53.91% / 34.93% / 11.16% | WEB |
| `time_in_hospital` mean / median / max | 4.4 / 4 / 14 | 4.40 / 4 / 14 | WEB |
| `num_medications` mean / median / max | 16.02 / 15 / 81 | 16.02 / 15 / 81 | WEB |
| Correlation `num_medications` vs `time_in_hospital` | r = 0.47 | 0.466 | WEB |
| Average stay by readmission group (<30 / >30 / NO) | 4.77 / 4.5 / 4.25 | 4.77 / 4.5 / 4.25 | WEB |
| `patient_nbr` distinct values | 71,518 | 71,518 | WEB |
| `race` is `?` | 2.2% | 2.2% | WEB |
| Glucose categories (Norm / >200 / >300) | 2.6K / 1.49K / 1.26K | 2,597 / 1,485 / 1,264 | WEB |
| `A1Cresult` values (>8 / Norm / >7) | 48.3% / 29.3% / 22.4% | 48.3% / 29.3% / 22.4% | WEB |
| Two columns dropped in cleaning | `examide`, `citoglipton` | both contain only "No" | LOCAL |

### 6.2 Sampling (H1)

[WEB] labels each chart with its basis, for example "Numbers computed on all 101,766 rows" and "Chart chosen from a 10,280-row sample (10.1% of file)". [LOCAL] used a 50,000-row working sample and says so. Against the full data:

| Statistic | 50,000-row sample | Full data |
|---|---|---|
| Readmitted "<30" rate | 11.17% | 11.16% |
| `time_in_hospital` vs `num_medications` | 0.465 | 0.466 |
| `num_procedures` vs `num_medications` | 0.385 | 0.386 |
| `time_in_hospital` vs `num_lab_procedures` | 0.318 | 0.318 |
| `num_lab_procedures` vs `num_medications` | 0.269 | 0.268 |
| `encounter_id` vs `patient_nbr` | 0.507 | 0.512 |

One small inconsistency: the chat text printed "~101,617" and "~101,440" rows in different runs, while the true count is 101,766 (Avaloka's own profile line also said 101,766).

### 6.3 Missing values and data types

| Observation | Edition | Evidence |
|---|---|---|
| `weight`: `?` is 96.9% of values, yet the Missing column shows **0%** (the column's own description says "mostly missing") | WEB | Column statistics, 09:16 |
| `race` `?` 2.2%, Missing 0% | WEB | Column statistics, 09:16 |
| In the cleaned working set of the training run on my prepared file, `?` is still present: `weight` 48,484 of 50,000 (97.0%), `race` 1,103, `payer_code` 19,655, `medical_specialty` 24,512, `diag_1/2/3` 6 / 165 / 677 | LOCAL | `diag.py` output |
| On the original file the local loader keeps `None` as a label: 0 missing in `max_glu_serum` and `A1Cresult`, as its documentation describes. The 47,412 and 41,684 missing values in my first training run came from my own preparation script (pandas' default parsing turns `None` into a missing value), not from Avaloka | LOCAL | `load_dataset` check; `local-run1` vs `local-run2b-train` |
| The hosted app does treat `None` in these two columns as empty (94.75% and 83.28%) | WEB | upload review, Column statistics |
| `diag_2` and `diag_3` shown as "Number", 650 and 670 distinct values, medians 425 and 403. Converting the columns to numbers and ignoring non-numeric entries reproduces exactly 650 / 670 and 425.0 / 403.0 (the file really has 749 and 790 distinct values). Missing shown as 0% | WEB | Column statistics; `final_check.py` |
| `diag_1`: the written insight says it ranges 3 to 999 "across 100,100 rows in the full file". That is 101,766 minus the 1,666 non-numeric entries I counted | WEB | `web-15-auto-insights-page-text.txt`; `final_check.py` |
| The written summary warns "Weight and payer_code contain only '?' placeholders" and lists only `max_glu_serum` (94.8%) and `A1Cresult` (83.3%) as "more than 20% empty". "Only" is too strong (`weight` has 3.1% real values; `payer_code` was about 39% `?` in the local working set), and the Missing column still shows 0% | WEB | `web-15-auto-insights-page-text.txt`; Column statistics |
| `patient_nbr`, an identifier, gets a histogram and a "median 45.51M", though its own card rates it "low value" | WEB | Auto Insights |
| `admission_type_id`, `discharge_disposition_id`, `admission_source_id` classed "numeric" (they appear to be category codes) | LOCAL | `columns` command |

Taken together: the hosted app treats the dataset's *explicit* placeholder `?` as a real category, while `None`, which in this dataset means "not measured", becomes a missing value. That is the reverse of what the dataset's coding implies. The local loader behaves differently: it keeps `None` as a label, as documented, and also keeps `?`. So the two editions disagree about `None`. The hosted written summary does notice the `?` placeholders; the statistics and the Missing column just do not act on them. I did not test whether a sentinel-value option exists.

The hosted cleaning panel itself says its backend handling of duplicates, empty cells and original-file retention is "not confirmed". It is candid about what it does not know.

### 6.4 Model evaluation and minority-class performance (H2)

[LOCAL] `avaloka train diabetic_binary2.csv --target readmit_30d --metric roc_auc` (the metric was my choice):

| Candidate | roc_auc (holdout) | CV roc_auc | Accuracy | F1 |
|---|---|---|---|---|
| gradient boosting (selected) | 0.6561 | 0.669 ± 0.004 | 0.889 | 0.030 |
| random forest | 0.6305 | 0.637 ± 0.009 | 0.888 | 0.005 |
| logistic regression | 0.6247 | 0.637 ± 0.006 | 0.888 | 0.036 |

Avaloka's verdict: **PASS, max safe deployment level 4/4**, because the model beats a roc_auc baseline of 0.500. The report lists accuracy and F1 but the verdict does not use them. A model that always says "not readmitted" scores 0.888 accuracy.

My independent check ([MINE], `step7.py`, scikit-learn HistGradientBoosting, 80/20 split, mean of 3 seeds, 0.5 threshold):

- Accuracy 0.889, equal to the "always no" baseline of 0.888.
- Recall for readmitted patients only **1–2%**; F1 0.02–0.05. Avaloka's F1 of 0.030 sits inside this range.
- Precision-recall AUC 0.23–0.24, about twice the 0.112 chance level. The model carries some ranking signal; it is not useful as a yes/no flag at the default threshold.

The model card's "Limitations" section contains only generic text. It says nothing about the 11% class imbalance.

### 6.5 Patient-level leakage (H3)

In the random split, 41.9% of test rows belong to a patient who also appears in training. The by-patient split removes this completely.

| Split | `patient_nbr` as feature | roc_auc | PR-AUC | Recall | F1 |
|---|---|---|---|---|---|
| Random | yes | 0.679 | 0.242 | 0.024 | 0.046 |
| Random | no | 0.676 | 0.230 | 0.017 | 0.032 |
| By patient | yes | 0.683 | 0.237 | 0.013 | 0.026 |
| By patient | no | 0.682 | 0.230 | 0.010 | 0.019 |

No meaningful inflation from the random split was seen (the by-patient result is slightly higher). With three seeds I did not test significance, so the careful reading is "no inflation detected for this model and dataset". Which features Avaloka's model actually used is not stated in its model card; its search of the files I inspected found no mention of `patient_nbr`.

### 6.6 Negative control (H4)

With `readmit_30d` randomly shuffled, [LOCAL] best roc_auc was 0.5107 (CV 0.506 ± 0.006). Avaloka: "does not beat the trivial baseline ... it has found nothing". Verdict **FAIL, deployment level 1/4**; the `beats_baseline` check failed. The failure its README describes for an earlier version (noise certified as production-ready) did not appear.

### 6.7 A reproducible training crash (documented upstream as F1)

This is defect **F1** in the project's own `docs/TEST_PLAN-CLI.md`, pinned by a strict-xfail test and marked "fix before release". I did not know that when I hit it; I reproduced it independently on real data (UCI diabetes, 101,766 rows), where it also fails, and what I add is the isolation, the minimal reproduction and a proposed fix.

[LOCAL] `avaloka train diabetic_binary.csv ...` stopped after profiling, sampling, cleaning and planning, with `TypeError: boolean value of NA is ambiguous`, reproduced twice (`local-run2-train`, `local-run2b-train`). The suggested remedy in the message (ragged rows or unusual encoding) did not match the cause.

- The full traceback points to scikit-learn's `SimpleImputer` (`modeling.py` line 300, then `_object_dtype_isnan`).
- My prepared file had empty cells in `max_glu_serum` and `A1Cresult` (my first script's pandas parsing had turned `None` into missing values). Avaloka's cleaned data had 34 pandas `string` columns, and two of them held `<NA>`.
- **Intervention:** renaming `None` to `NotMeasured` (Section 3) made the same data train successfully (`local-run3-train`).
- **Minimal reproduction** (Appendix A): the same error from a four-row table.
- **Control:** Avaloka's documented training example on its own sample data ran correctly (random forest, f1_macro 0.4121 vs baseline 0.1675, PASS), so training works in my environment.

The quality score also differed between the analysis run on the original file (96/100, 2 issues) and the training run on my prepared file (72/100, 4 issues). The two files differ, so this is not a like-for-like comparison.

### 6.8 The hosted chat assistant

The Insights Assistant describes itself as answering questions about the charts. I asked four factual questions; none was answered correctly:

| Question | Reply | What was available |
|---|---|---|
| How much of the weight column is missing? | "The provided dataset does not include a weight column" | `weight` is in the file (96.9% `?`) |
| What is the average `time_in_hospital`? | Only the three group averages; says the overall mean "isn't provided" | The right-hand card on screen shows mean 4.4 |
| What share of rows are "<30"? | Says it would need counts | The `readmitted` card shows "<30" at 11.2% |
| Calculate the readmission rate on the entire dataset | Says it cannot, from the charts | (no plan restriction message was shown) |

It declined to guess, which is better than a wrong number. But it could not see facts displayed on its own page, and the weight answer states a scope limit as a fact about the data.

### 6.9 Smaller observations
- Auto Insights chose different insights for the same file in different sessions (3 on 10 Nov, 5 on 15 Nov; the 10 Nov session was exploratory, before the hackathon window).
- The headline "Longer stays for >30-day readmissions" compares >30 (4.5 days) with NO (4.25), while the "<30" group has the longest average stay (4.77). The text beneath does say the gap is small (12% from lowest to highest), which is accurate (4.77 / 4.25 = 1.12). I did not test whether the differences are meaningful.
- The model card says "Features: 46" while its data-sufficiency check says "47 features".

## 7. What this means

For a decision such as targeting follow-up care for patients, Avaloka's computations can be trusted for the statistics it displays. The step that still needs a person is judging usefulness: a weak classifier on a rare outcome can pass its checks while flagging almost nobody. Nothing here is a clinical claim, and none of the associations shown are causal.

## 8. Recommendations for Avaloka (each tied to evidence above)

1. Include minority-class metrics (recall, PR-AUC or F1) in the validation verdict and add the class balance to the model card (6.4).
2. Detect common missing-value placeholders such as `?`, and show them in the Missing column (6.3).
3. Give IDs and code columns (`patient_nbr`, diagnosis codes) a categorical or identifier role instead of numeric summaries (6.3).
4. Convert pandas `NA` in text columns before imputation, and make the error message name the real cause (6.7).
5. Let the chat assistant read the displayed column cards, and phrase scope limits as limits ("I can't see that column here") instead of facts about the data (6.8).
6. Keep Auto Insights stable between sessions for the same file, or explain why they change (6.9).

**Contribution.** I turned recommendation 4 into a pull request: [guruvaidev/avaloka#104](https://github.com/guruvaidev/avaloka/pull/104), "fix(modeling): train on text columns that contain missing values (F1)". It adds one step to the categorical pipeline (`avaloka/modeling.py`), four regression tests that fail without the fix, flips the F1 strict-xfail test to a plain pass, and updates the test plan and changelog. On my branch the fast suite gives 330 passed, 2 skipped, 8 xfailed and 0 failed. The change was drafted with AI assistance and reviewed and run by me.

## 9. Limitations

- One dataset, one use case, one machine. Avaloka runs used a single seed; my independent model used three.
- No significance testing; small differences (for example in 6.5) should not be over-read.
- [WEB] evidence is a single session on 15 Nov 2026; [LOCAL] evidence is from 14 Nov 2026.
- I changed the input for the model runs (Section 3) and chose the metric `roc_auc`. A different metric or input handling could change the verdict. An early version of my preparation script also altered the input unintentionally; I found and corrected this on 30 Nov 2026 (Section 11).
- I did not evaluate the open-source scheduler, Ray swarm mode, the paid features, or deployment.
- My independent model is not identical to Avaloka's, so the two sets of roc_auc scores are not directly comparable.

## 10. Reproducibility

Reviewer Friendly report : https://drive.google.com/file/d/1UOoYj6tL1yagdmzpeevLrbTmQHxDg8XA/view?usp=sharing
Everything is in this repository: `local/` holds the Avaloka output bundles (`local-run1`, `local-run2-train`, `local-run2b-train`, `local-run3-train`, `local-run4-shuffled`, `control-train`) and my scripts; `website/` holds the dated screenshots. Each Avaloka bundle contains its own generated `analysis.py`, lineage and validation files.

```
git clone https://github.com/guruvaidev/avaloka.git && cd avaloka
./scripts/install.sh && source .venv/bin/activate
python check_key.py        # ground truth
python step7.py            # independent split comparison (needs diabetic_binary2.csv)
```

## 11. Process notes

- On 10 Nov 2026, before the hackathon window, I explored the hosted app on this dataset. That session shaped what I decided to test, but none of its screenshots are used as evidence here (they are in `website-10-nov-rehearsal/`).
- On 14 Nov, hosted uploads failed with "Failed to persist session. Please retry." (22:27 and 23:04 IST) for this and other CSV files, and the support form showed an email-service error. I reported it by email and through support (reference #FC8F9BD8). The upload worked on 15 Nov at 09:05 IST. I did not diagnose the cause.
- The organisers confirmed that running the open-source edition is acceptable if results are labelled by edition.
- **Correction, 30 Nov 2026.** An earlier version of this report said the local edition turns `None` into a missing value. That was wrong: my own first preparation script did it (pandas' default CSV parsing), and the local loader on the original file reports 0 missing. I corrected Sections 3, 6.3 and 6.7. The crash itself (F1) is unaffected: any missing value in a text column triggers it.

## 12. References

- Strack, B., DeShazo, J. P., Gennings, C., Olmo, J. L., Ventura, S., Cios, K. J., Clore, J. N. (2014). Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records. *BioMed Research International.*
- UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008
- Avaloka: https://avaloka.ai and https://github.com/guruvaidev/avaloka (README, `docs/EDITIONS.md`, `docs/benchmarks.md`, `docs/INSTALL.md`)

---

## Appendix A: minimal reproduction of the training error

```python
import pandas as pd
from sklearn.impute import SimpleImputer

df = pd.DataFrame({"a": pd.array(["x", None, "y", "x"], dtype="string")})
SimpleImputer(strategy="most_frequent").fit(df)
# TypeError: boolean value of NA is ambiguous
```
Run with pandas 2.3.3 and scikit-learn 1.9.1 (saved as `repro_string_na.py`).

## Appendix B: evidence index

| What | Where |
|---|---|
| [WEB] upload review, empty-cell panel (15 Nov 09:05) | `website/web-01-upload-review.png` |
| [WEB] cleaning rules ("not confirmed") (09:06) | `web-02-cleaning-rules-not-confirmed.png`, `web-03-skip-tooltip.png` |
| [WEB] Auto Insights: readmission chart and data table (09:07) | `web-04-chart1-readmitted.png`, `web-05-chart1-data-table.png` |
| [WEB] Auto Insights: glucose, patient_nbr, scatter (09:08) | `web-06-glucose-missing-pie.png`, `web-07-patient-nbr-histogram.png`, `web-08-scatter-r047.png` |
| [WEB] Insights Assistant answers (09:09–09:10) | `web-09-assistant-weight-answer.png`, `web-10-assistant-average-answer.png`, `web-11-assistant-share-answer.png`, `web-12-assistant-entire-dataset-answer.png` |
| [WEB] Column statistics (09:16) | `web-13-column-statistics-weight-race.png`, `web-14-column-statistics-diag-glucose-a1c.png` |
| [WEB] Auto Insights page text, written summary (09:06 AM) | `web-15-auto-insights-page-text.txt` |
| Upload failures, plan limits, support (14 Nov, 22:27–23:07 IST) | `web-14nov-01-upload-failed-2227.png` to `web-14nov-08-support-query-submitted-2307.png` |
| [LOCAL] analyze run | `local/local-run1/` |
| [LOCAL] crashed training runs | `local/local-run2-train/`, `local/local-run2b-train/` |
| [LOCAL] control run | `local/control-train/`, `control.log` |
| [LOCAL] model run | `local/local-run3-train/`, `run3.log` |
| [LOCAL] shuffled-label run | `local/local-run4-shuffled/`, `run4.log` |
| [MINE] scripts | `check_key.py`, `step2.py`, `diag.py`, `final_check.py`, `make_binary*.py`, `make_shuffled.py`, `step7.py`, `repro_string_na.py` |
