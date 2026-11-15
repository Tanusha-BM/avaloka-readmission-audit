import numpy as np
import pandas as pd
df = pd.read_csv("diabetic_binary2.csv")
rng = np.random.default_rng(42)
df["readmit_30d"] = rng.permutation(df["readmit_30d"].values)
df.to_csv("diabetic_shuffled.csv", index=False)
print(df.shape, "share of 1s:", round(df["readmit_30d"].mean(), 4))
