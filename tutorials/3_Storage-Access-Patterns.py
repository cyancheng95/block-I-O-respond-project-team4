import math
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
# 儲存存取模式探索 (Storage Access Patterns)
# ==========================================
# 1. 依時間順序排序，並計算相鄰 I/O 請求的 Offset 絕對差值
df = df.sort_values('time').reset_index(drop=True)
df['Offset_Diff'] = df['Offset'].diff().abs()

# 判斷是否為完全連續（循序）存取：前一次的 Offset + 前一次的 Size == 當前的 Offset
df['Prev_End'] = df['Offset'].shift(1) + df['Size'].shift(1)
df['Is_Sequential'] = (df['Offset'] == df['Prev_End'])

seq_ratio = df['Is_Sequential'].mean() * 100
print("=== 儲存存取模式與空間局部性統計 ===")
print(f"完全循序存取 (Sequential Access) 比例: {seq_ratio:.2f}%")
print("\n相鄰請求 Offset 差值分佈統計:")
print(df['Offset_Diff'].describe())

# 2. 產出圖表 A：存取軌跡圖 (Offset Over Time)
# 取前 2000 筆資料觀察磁碟區塊的存取軌跡（斜線代表循序讀寫，散點代表隨機跳躍）
fig_offset = px.scatter(df.head(2000), x='time', y='Offset', color='Type',
                        title="Storage Access Patterns (Offset Over Time)",
                        labels={'time': 'Timestamp', 'Offset': 'Disk Offset (Bytes)'})
fig_offset.show()

# 3. 產出圖表 B：Offset 跳躍距離分佈直方圖（觀察空間局部性集中度）
# 過濾掉差值為 0 的極端情況並使用 Log 軸觀察跨度
valid_diff = df[df['Offset_Diff'] > 0]
# 先取 log10 再分組（直接用 log_x 時，直方圖的分組會失真）
sample = valid_diff.sample(min(10000, len(valid_diff)), random_state=42).copy()
sample['log_diff'] = sample['Offset_Diff'].astype(float).map(math.log10)
fig_diff = px.histogram(sample, x='log_diff', color='Type', nbins=50,
                        title="Offset Difference Distribution (Log Scale)",
                        labels={'log_diff': 'log10(Offset Jump Distance in Bytes)'})
fig_diff.show()

fig_offset.write_html(ASSETS / "chart_6.html")
fig_diff.write_html(ASSETS / "chart_7.html")
print("圖表已存到:", ASSETS)
