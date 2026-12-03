from pathlib import Path

import pandas as pd
import plotly.express as px

# CSV 與本程式放在同一個資料夾 (tutorials/)，圖表存到 repo 根目錄的 assets/
HERE = Path(__file__).resolve().parent
DATA = HERE / "CAM-02-SRV-lvm3.csv"
ASSETS = HERE.parent / "assets"
ASSETS.mkdir(exist_ok=True)

# 1. 讀取資料
cols = ["Timestamp", "Hostname", "DiskNumber", "Type", "Offset", "Size", "ResponseTime"]
df = pd.read_csv(DATA, names=cols)

print("--- 基本資訊 ---")
print("總筆數:", len(df))
print(df["Type"].value_counts())

# 2. 轉換時間與單位
df["time"] = pd.to_datetime((df["Timestamp"] - 116444736000000000) // 10, unit="us")
df["resp_ms"] = df["ResponseTime"] / 10_000

print("\n--- 統計數據 ---")
print(df[["Size", "resp_ms"]].describe())

# 3. 探索性圖表 (Plotly)
# 圖表一：讀寫比例長條圖 (Operation Distribution)
type_counts = df["Type"].value_counts().reset_index()
type_counts.columns = ["Type", "Count"]
fig_type = px.bar(type_counts, x="Type", y="Count", title="Read vs Write Operation Distribution")

# 圖表二：請求大小分佈直方圖 (抽樣最多 10 萬筆，避免 HTML 過大)
sample = df.sample(min(100_000, len(df)), random_state=42)
fig_size = px.histogram(sample, x="Size", nbins=50, title="Request Size Distribution (Sample)")

# 圖表三：I/O 時間序列圖 (取時間最早的 1000 筆)
df_sorted = df.sort_values("time").head(1000)
fig_time = px.line(df_sorted, x="time", y="resp_ms", color="Type", title="Response Time Over Time (Sample)")

# 4. 顯示並存檔
for i, fig in enumerate([fig_type, fig_size, fig_time], start=1):
    fig.show()
    output = ASSETS / f"chart_{i}.html"
    fig.write_html(output)
    print("已儲存:", output)
