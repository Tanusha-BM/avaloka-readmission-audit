import pandas as pd
df = pd.read_csv("diabetic_data.csv")
s = pd.read_parquet("local-run1/transformed_dataset.parquet")
print("full   <30 rate: %.2f%%" % (100 * (df["readmitted"] == "<30").mean()))
print("sample <30 rate: %.2f%%" % (100 * (s["readmitted"] == "<30").mean()))
print("citoglipton values:", list(df["citoglipton"].unique()))
print("examide values:", list(df["examide"].unique()))
for c in ["time_in_hospital", "num_medications"]:
    print("%s: mean %.2f, median %.1f, max %d" % (c, df[c].mean(), df[c].median(), df[c].max()))
pairs = [("time_in_hospital", "num_medications"), ("num_procedures", "num_medications"),
         ("time_in_hospital", "num_lab_procedures"), ("num_lab_procedures", "num_medications"),
         ("encounter_id", "patient_nbr")]
for a, b in pairs:
    print("%s vs %s: full r=%.3f, sample r=%.3f" % (a, b, df[a].corr(df[b]), s[a].corr(s[b])))
