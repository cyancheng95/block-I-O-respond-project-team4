from pathlib import Path
import pandas as pd
import plotly.express as px

DATA = Path(__file__).resolve().parent.parent / "data" / "CAM-02-SRV-lvm3.csv"

cols = ["Timestamp", "Hostname", "DiskNumber", "Type", "Offset", "Size", "ResponseTime"]
df = pd.read_csv("../data/CAM-02-SRV-lvm3.csv", names=cols)

df["time"] = pd.to_datetime((df["Timestamp"] - 116444736000000000) // 10, unit="us")
df["resp_ms"] = df["ResponseTime"] / 10_000

# ==========================================
# Task 3: 回應時間調查 (Response-time Investigation)
# ==========================================
# 計算讀寫延遲的統計量（中位數、p95、p99、平均值）
latency_summary = df.groupby('Type')['resp_ms'].agg(
    median='median',
    p95=lambda x: x.quantile(0.95),
    p99=lambda x: x.quantile(0.99),
    mean='mean',
    max='max'
).reset_index()

print("=== Task 3: 延遲統計摘要 ===")
print(latency_summary)

# 產出圖表 A：讀寫延遲分佈盒鬚圖
fig_box = px.box(df, x='Type', y='resp_ms', log_y=True, 
                 title="Task 3: Read vs Write Response Time Distribution")
fig_box.show()

# 產出圖表 B：請求大小 vs. 回應時間散佈圖
fig_scatter = px.scatter(df.sample(min(5000, len(df))), x='Size', y='resp_ms', color='Type',
                         title="Task 3: Request Size vs Response Time",
                         labels={'Size': 'Request Size (Bytes)', 'resp_ms': 'Response Time (ms)'})
fig_scatter.show()
