from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

# CSV 與本程式放在同一個資料夾 (tutorials/)，圖表存到 repo 根目錄的 assets/
HERE = Path(__file__).resolve().parent
DATA = HERE / "CAM-02-SRV-lvm3.csv"
ASSETS = HERE.parent / "assets"
ASSETS.mkdir(exist_ok=True)

# 切「天」用的時區（相對 UTC 的偏移小時）。0 = UTC（與其他圖表一致）；要用台灣時間就改成 8
TZ_HOURS = 0

if not DATA.exists():
    raise SystemExit(f"找不到 {DATA}，請把 CAM-02-SRV-lvm3.csv 放在 tutorials/")

# ==========================================
# 每天的 Read / Write 請求數 (Requests per Day)
# ==========================================
# 1. 讀取資料：只需要 Timestamp 與 Type 兩欄（檔案沒有標題列）
cols = ["Timestamp", "Hostname", "DiskNumber", "Type", "Offset", "Size", "ResponseTime"]
df = pd.read_csv(DATA, names=cols, usecols=["Timestamp", "Type"])

# 2. 時間換算：Windows filetime (100 ns，自 1601-01-01 起算) → Unix 秒 → 依時區換成「當地」秒數
FILETIME_EPOCH = 116_444_736_000_000_000  # 1601-01-01 到 1970-01-01 之間的 100 ns 數
UNITS_PER_SEC = 10_000_000                # 100 ns → 秒
sec = (df["Timestamp"] - FILETIME_EPOCH) // UNITS_PER_SEC
local_sec = sec + TZ_HOURS * 3600
hour = local_sec // 3600  # 自 1970-01-01 00:00（當地時間）起算的小時序號

# 3. 每小時的讀、寫請求數；沒有任何請求的小時補 0，折線才不會跨過空窗
hourly = df.groupby([hour.rename("hour"), "Type"]).size().unstack(fill_value=0)
for t in ("Read", "Write"):
    if t not in hourly:
        hourly[t] = 0
hourly = hourly[["Read", "Write"]].astype("int64")
hourly = hourly.reindex(range(int(hourly.index.min()), int(hourly.index.max()) + 1), fill_value=0)

# 4. 每天的讀、寫請求數
#    第一天與最後一天通常不滿 24 小時，所以另外算「當天涵蓋幾小時」與「每小時平均」，比較才公平
daily = hourly.groupby(hourly.index // 24).sum().rename(columns={"Read": "reads", "Write": "writes"})
lo, hi = int(local_sec.min()), int(local_sec.max())  # trace 的起訖秒（當地時間）
daily["covered_hours"] = [
    max(0, min((d + 1) * 86400, hi) - max(d * 86400, lo)) / 3600 for d in daily.index
]
daily["reads_per_hour"] = daily["reads"] / daily["covered_hours"]
daily["writes_per_hour"] = daily["writes"] / daily["covered_hours"]
daily["date"] = pd.to_datetime(daily.index * 86400, unit="s").strftime("%Y-%m-%d")
daily["weekday"] = pd.to_datetime(daily["date"]).dt.day_name()
daily = daily.reset_index(drop=True)

# 5. 文字摘要
print("--- 每天的讀寫請求數 (天以 UTC%+d 切分) ---" % TZ_HOURS)
print(daily[["date", "weekday", "reads", "writes", "covered_hours", "reads_per_hour", "writes_per_hour"]]
      .to_string(index=False, float_format=lambda v: f"{v:,.1f}"))
print("總筆數:", int(daily["reads"].sum() + daily["writes"].sum()))

for name, col in (("Write", "writes"), ("Read", "reads")):
    top = daily.loc[daily[col].idxmax()]
    print(f"\n{name} 總數最多的一天: {top['date']} ({top['weekday']}), {int(top[col]):,} 筆, 涵蓋 {top['covered_hours']:.1f} 小時")
    top_rate = daily.loc[daily[col + "_per_hour"].idxmax()]
    if top_rate["date"] != top["date"]:
        print(f"  但每小時平均 {name} 最高的是 {top_rate['date']} ({top_rate['weekday']}), "
              f"約 {top_rate[col + '_per_hour']:,.0f} 筆/小時（頭尾兩天不滿 24 小時，用平均比較較公平）")
    day_no = int(pd.Timestamp(top["date"]).timestamp() // 86400)
    h = hourly[(hourly.index // 24) == day_no][name]
    if h.sum() > 0:
        pk = int(h.idxmax())
        print(f"  該天 {name} 最多的小時: {pk % 24:02d}:00-{pk % 24:02d}:59 (UTC{TZ_HOURS:+d}), "
              f"{int(h.loc[pk]):,} 筆, 佔當天 {name} 的 {h.loc[pk] / h.sum():.1%}")

# 6. 圖表 A：每天的讀寫請求數長條圖（按鈕可切換「每天總數」與「每小時平均」）
labels = [f"{d}<br>{w[:3]} ({c:.0f} h)" for d, w, c in zip(daily["date"], daily["weekday"], daily["covered_hours"])]
top_write_date = daily.loc[daily["writes"].idxmax(), "date"]
fig_day = go.Figure()
fig_day.add_trace(go.Bar(name="Read", x=labels, y=daily["reads"].tolist(), marker_color="#4C78A8"))
fig_day.add_trace(go.Bar(name="Write", x=labels, y=daily["writes"].tolist(), marker_color="#E45756"))
fig_day.update_layout(
    title=dict(text=f"Read vs Write Requests per Day (most writes: {top_write_date})", y=0.96, yanchor="top"),
    margin=dict(t=130),  # 上方留空間放按鈕，避免壓到標題
    barmode="group",
    xaxis_title=f"Date / weekday / hours of trace covered (days split in UTC{TZ_HOURS:+d})",
    yaxis_title="Requests per day",
    updatemenus=[dict(
        type="buttons", direction="right", x=0, xanchor="left", y=1.02, yanchor="bottom",
        buttons=[
            dict(label="Requests per day", method="update",
                 args=[{"y": [daily["reads"].tolist(), daily["writes"].tolist()]},
                       {"yaxis.title.text": "Requests per day"}]),
            dict(label="Average per hour", method="update",
                 args=[{"y": [daily["reads_per_hour"].round(1).tolist(), daily["writes_per_hour"].round(1).tolist()]},
                       {"yaxis.title.text": "Average requests per hour"}]),
        ],
    )],
)

# 7. 圖表 B：逐小時的讀寫請求數時間序列（可拖曳下方滑桿縮放時間範圍）
t = pd.to_datetime(hourly.index * 3600, unit="s")
fig_hour = go.Figure()
fig_hour.add_trace(go.Scatter(name="Read", x=t, y=hourly["Read"].tolist(), mode="lines", line=dict(color="#4C78A8")))
fig_hour.add_trace(go.Scatter(name="Write", x=t, y=hourly["Write"].tolist(), mode="lines", line=dict(color="#E45756")))
fig_hour.update_layout(
    title="Read vs Write Requests per Hour",
    xaxis_title=f"Time (UTC{TZ_HOURS:+d})",
    yaxis_title="Requests per hour",
)
fig_hour.update_xaxes(rangeslider_visible=True)

# 8. 顯示並存檔（接在 chart_1 ~ chart_7 之後）
for i, fig in enumerate([fig_day, fig_hour], start=8):
    fig.show()
    output = ASSETS / f"chart_{i}.html"
    fig.write_html(output)
    print("已儲存:", output)
