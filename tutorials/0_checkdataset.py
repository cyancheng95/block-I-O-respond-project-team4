from pathlib import Path

import pandas as pd

# CSV 與本程式放在同一個資料夾 (tutorials/)
DATA = Path(__file__).resolve().parent / "CAM-02-SRV-lvm3.csv"

cols = ["Timestamp", "Hostname", "DiskNumber", "Type", "Offset", "Size", "ResponseTime"]
df = pd.read_csv(DATA, names=cols)

print("總筆數:", len(df))
print(df["Type"].value_counts())
print(df["Hostname"].unique(), df["DiskNumber"].unique())

# 時間換算：Windows filetime → 一般時間
df["time"] = pd.to_datetime((df["Timestamp"] - 116444736000000000) // 10, unit="us")
print(df["time"].min(), "~", df["time"].max())

# 回應時間：100ns → 毫秒
df["resp_ms"] = df["ResponseTime"] / 10_000
print(df[["Size", "resp_ms"]].describe())
