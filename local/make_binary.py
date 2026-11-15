import pandas as pd
df = pd.read_csv("diabetic_data.csv")
df["readmit_30d"] = (df["readmitted"] == "<30").astype(int)
df = df.drop(columns=["readmitted"])
df.to_csv("diabetic_binary.csv", index=False)
print(df.shape, "share of 1s:", round(df["readmit_30d"].mean(), 4))
