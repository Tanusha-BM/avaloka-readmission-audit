import os
import numpy as np
import pandas as pd
import sklearn
print("pandas", pd.__version__, "| scikit-learn", sklearn.__version__, "| numpy", np.__version__)
p = "local-run2b-train/transformed_dataset.parquet"
print("transformed file exists:", os.path.exists(p))
if os.path.exists(p):
    t = pd.read_parquet(p)
    print("shape:", t.shape)
    print(t.dtypes.astype(str).value_counts().to_string())
    na = {c: int(t[c].isna().sum()) for c in t.columns if t[c].isna().any()}
    print("columns with missing values:", na)
    q = {c: int((t[c] == "?").sum()) for c in t.select_dtypes(exclude="number").columns}
    print("columns still containing '?':", {c: n for c, n in q.items() if n > 0})
