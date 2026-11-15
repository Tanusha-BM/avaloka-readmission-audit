import pandas as pd
df = pd.read_csv("diabetic_data.csv", keep_default_na=False)
df["readmit_30d"] = (df["readmitted"] == "<30").astype(int)
df = df.drop(columns=["readmitted"])
for c in ["max_glu_serum", "A1Cresult"]:
    df[c] = df[c].replace("None", "NotMeasured")
df.to_csv("diabetic_binary2.csv", index=False)
print(df.shape, "share of 1s:", round(df["readmit_30d"].mean(), 4))
print(df["max_glu_serum"].value_counts().to_dict())
print(df["A1Cresult"].value_counts().to_dict())
