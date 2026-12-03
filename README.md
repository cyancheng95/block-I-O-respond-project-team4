# 磁碟 I/O 分析：MSR Cambridge Block I/O Traces

網站首頁:
https://cyancheng95.github.io/block-I-O-respond-project-team4/

> 【待填】課程名稱、組員、指導老師

## 專案簡介

本專案分析 MSR Cambridge Block I/O Traces 的磁碟 I/O 行為，包含讀寫比例、請求大小、回應時間與存取局部性。分析圖表以 Plotly 互動式 HTML 呈現。

**研究問題**：【待填】

## 資料集摘要

| 項目 | 內容 |
|---|---|
| 資料集 | MSR Cambridge Block I/O Traces（完整資料集為 13 台伺服器、36 個磁碟區） |
| 本專案使用 | `CAM-02-SRV-lvm3.csv`（主機 `proj`，磁碟 3） |
| 請求數 | 2,244,644 |
| 讀 / 寫 | 2,128,303（94.82%）/ 116,341（5.18%） |
| 時間範圍 | 2007-02-22 17:00 至 2007-03-01 16:59（UTC），約 7 天 |
| 請求大小 | 中位數 4 KiB，平均約 9.7 KiB，最大 512 KiB |

## 欄位格式

CSV **沒有標題列**，欄位順序如下：

| 欄位 | 說明 | 原始單位 | 分析時轉換 |
|---|---|---|---|
| Timestamp | I/O 發出時間 | Windows filetime（100 ns，自 1601-01-01 起） | datetime（UTC） |
| Hostname | 主機名稱 | 文字 | — |
| DiskNumber | 邏輯磁碟編號 | 整數 | — |
| Type | Read 或 Write | 文字 | — |
| Offset | 起始位置 | bytes | — |
| Size | 傳輸大小 | bytes | — |
| ResponseTime | I/O 完成時間 | 100 ns | ms |

完整對照表：[MSR_欄位單位對照表.xlsx](assets/MSR_欄位單位對照表.xlsx)

## 下載

資料檔不放在本 repo，請至 [SNIA IOTTA Repository](https://iotta.snia.org/traces/block-io/388) 下載。

## 使用方式

1. 下載資料並解壓縮，將 `CAM-02-SRV-lvm3.csv` 放入 `tutorials/`。
2. 安裝套件（Python 3.11）：
   ```
   py -m pip install pandas plotly
   ```
3. 在 repo 根目錄依序執行：
   ```
   py tutorials/0_checkdataset.py
   py tutorials/1_drawthepicture.py
   py tutorials/2_ResponseTime-Investigation.py
   py tutorials/3_Storage-Access-Patterns.py
   ```

| 程式 | 內容 | 輸出 |
|---|---|---|
| `0_checkdataset.py` | 檢查筆數、時間範圍、基本統計 | 終端機文字 |
| `1_drawthepicture.py` | 讀寫比例、請求大小、回應時間序列 | `chart_1`～`chart_3` |
| `2_ResponseTime-Investigation.py` | 回應時間分析 | `chart_4`、`chart_5` |
| `3_Storage-Access-Patterns.py` | 存取模式分析 | `chart_6`、`chart_7` |

圖表存於 `assets/`，下載後以瀏覽器開啟。部分圖表使用抽樣資料。
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_1.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_2.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_3.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_4.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_5.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_6.html
https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/chart_7.html


## 分析結果

### 回應時間（ms）

| 類型 | 中位數 | 平均 | p95 | p99 | 最大值 |
|---|---|---|---|---|---|
| Read | 0.106 | 0.484 | 1.309 | 9.374 | 175.374 |
| Write | 0.194 | 0.582 | 4.570 | 6.059 | 7.542 |

讀取的中位數與 p95 低於寫入，但 p99 與最大值高於寫入，顯示少數讀取請求有明顯的長尾延遲。

### 存取模式

- 完全循序存取比例：18.13%
- 相鄰請求 Offset 差值：中位數 64 KiB，75% 在 184 KiB 以內，顯示一定的空間局部性
- 平均差值約 2.85 GB，受少數長距離跳躍影響

以上結果僅代表本專案使用的單一磁碟，不能推論到整個資料集。

## 專案結構

```
.
├── README.md
├── .gitignore
├── assets/       # 圖表與欄位對照表
└── tutorials/    # 分析程式（資料檔只放本機）
```

## 參考資料

- Narayanan, D., Donnelly, A., Rowstron, A. *Write Off-Loading: Practical Power Management for Enterprise Storage.* FAST '08. [PDF](https://www.usenix.org/legacy/event/fast08/tech/full_papers/narayanan/narayanan.pdf)
- 格式參考：[cacheMon/cache_dataset](https://github.com/cacheMon/cache_dataset)
