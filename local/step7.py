import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.metrics import (roc_auc_score, average_precision_score, accuracy_score,
                             precision_score, recall_score, f1_score)

df = pd.read_csv("diabetic_binary2.csv")
y = df["readmit_30d"].values
groups = df["patient_nbr"].values
X_all = df.drop(columns=["readmit_30d", "encounter_id"])
for c in X_all.select_dtypes(include="object").columns:
    X_all[c] = X_all[c].astype("category").cat.codes

def evaluate(X, tr, te, seed):
    model = HistGradientBoostingClassifier(random_state=seed)
    model.fit(X.iloc[tr], y[tr])
    p = model.predict_proba(X.iloc[te])[:, 1]
    pred = (p >= 0.5).astype(int)
    return dict(auc=roc_auc_score(y[te], p), pr_auc=average_precision_score(y[te], p),
                acc=accuracy_score(y[te], pred), prec=precision_score(y[te], pred, zero_division=0),
                rec=recall_score(y[te], pred), f1=f1_score(y[te], pred, zero_division=0))

rows = []
idx = np.arange(len(df))
for seed in [1, 2, 3]:
    tr_r, te_r = train_test_split(idx, test_size=0.2, stratify=y, random_state=seed)
    tr_g, te_g = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed).split(idx, y, groups))
    if seed == 1:
        print("random split: share of test rows whose patient is also in train:",
              round(float(np.isin(groups[te_r], groups[tr_r]).mean()), 3))
        print("by-patient split: same share:",
              round(float(np.isin(groups[te_g], groups[tr_g]).mean()), 3))
    for split_name, (tr, te) in {"random": (tr_r, te_r), "by_patient": (tr_g, te_g)}.items():
        for feat_name, X in {"with_patient_nbr": X_all, "without_patient_nbr": X_all.drop(columns=["patient_nbr"])}.items():
            r = evaluate(X, tr, te, seed)
            r.update(split=split_name, features=feat_name)
            rows.append(r)
        print("done seed", seed, split_name, flush=True)

res = pd.DataFrame(rows)
print(res.groupby(["split", "features"])[["auc", "pr_auc", "acc", "prec", "rec", "f1"]].mean().round(3).to_string())
print("always-no accuracy:", round(1 - y.mean(), 3), "| PR-AUC of a coin flip (= share of readmitted):", round(float(y.mean()), 3))
