from pathlib import Path

import pandas as pd
import plotly.express as px

HERE = Path(__file__).resolve().parent
DATA = HERE / "CAM-02-SRV-lvm3.csv"
ASSETS = HERE.parent / "assets"
ASSETS.mkdir(exist_ok=True)

cols = ["Timestamp", "Hostname", "DiskNumber", "Type", "Offset", "Size", "ResponseTime"]
df = pd.read_csv(DATA, names=cols)

df["time"] = pd.to_datetime((df["Timestamp"] - 116444736000000000) // 10, unit="us")
df["resp_ms"] = df["ResponseTime"] / 10_000

# ==========================================
# 回應時間調查 (Response-time Investigation)
# ==========================================
# 計算讀寫延遲的統計量（中位數、p95、p99、平均值）
latency_summary = df.groupby('Type')['resp_ms'].agg(
    median='median',
    p95=lambda x: x.quantile(0.95),
    p99=lambda x: x.quantile(0.99),
    mean='mean',
    max='max'
).reset_index()

print("=== 延遲統計摘要 ===")
print(latency_summary)

# 產出圖表 A：讀寫延遲分佈盒鬚圖
# 盒鬚圖只抽樣 10 萬筆，避免瀏覽器卡住（上面的統計表仍用全部資料）
fig_box = px.box(df.sample(min(100000, len(df)), random_state=42), x='Type', y='resp_ms', log_y=True, 
                 title="Read vs Write Response Time Distribution (Sample)")
fig_box.show()

# 產出圖表 B：請求大小 vs. 回應時間散佈圖
fig_scatter = px.scatter(df.sample(min(5000, len(df))), x='Size', y='resp_ms', color='Type',
                         title="Request Size vs Response Time",
                         labels={'Size': 'Request Size (Bytes)', 'resp_ms': 'Response Time (ms)'})
fig_scatter.show()

fig_box.write_html(ASSETS / "chart_4.html")
fig_scatter.write_html(ASSETS / "chart_5.html")
print("圖表已存到:", ASSETS)
