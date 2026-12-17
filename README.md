# Disk I/O Analysis: MSR Cambridge Block I/O Traces

Full report:
[https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/index.html](https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/index.html)

> **Course**: Operating Systems | **Instructor**: 法沙可 (Prof. Isack Farady) | **Group 4 · Topic 3**
>
> **Members**: 鄭心田 (1140316), 林璇 (1140323), 游閔云 (1140325), 陳韋廷 (1140328), 梁伊岑 (1140336), 呂飛霏 (1140359)

## Division of Work

| Task | Members |
|---|---|
| Running code and generating charts | 梁伊岑, 鄭心田 |
| Building the website | 陳韋廷, 呂飛霏 |
| Writing the presentation script | 游閔云, 林璇 |

## Project Overview

This project analyzes disk I/O behavior in the MSR Cambridge Block I/O Traces, including the read/write ratio, request size, response time, and access locality. The charts are presented as interactive Plotly HTML files.

**Research questions**:

1. Do read and write response-time distributions differ? (median, p95, p99 and maximum)
2. Is there a clear relationship between request size and response time?
3. Is access mostly sequential or scattered, and do offset differences between consecutive requests show spatial locality?

The project also looks at when requests happen: on which day writes are most frequent (Figures 8 and 9).

## Dataset Summary

| Item | Details |
|---|---|
| Dataset | MSR Cambridge Block I/O Traces (the full dataset covers 13 servers and 36 volumes) |
| Used in this project | `CAM-02-SRV-lvm3.csv` (host `proj`, disk 3) |
| Number of requests | 2,244,644 |
| Reads / Writes | 2,128,303 (94.82%) / 116,341 (5.18%) |
| Time range | 2007-02-22 17:00 to 2007-03-01 16:59 (UTC), about 7 days |
| Request size | Median 4 KiB, mean about 9.7 KiB, max 512 KiB |

## Field Format

The CSV has **no header row**. The columns are in this order:

| Field | Description | Original unit | Converted to |
|---|---|---|---|
| Timestamp | Time the I/O was issued | Windows filetime (100 ns since 1601-01-01) | datetime (UTC) |
| Hostname | Host name | Text | — |
| DiskNumber | Logical disk number | Integer | — |
| Type | Read or Write | Text | — |
| Offset | Starting offset | bytes | — |
| Size | Transfer size | bytes | — |
| ResponseTime | Time to complete the I/O | 100 ns | ms |

Full field and unit reference: [MSR_欄位單位對照表.xlsx](https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/MSR_欄位單位對照表.xlsx)

## Download

The data files are not included in this repo. Download them from the [SNIA IOTTA Repository](https://iotta.snia.org/traces/block-io/388).

## Usage

1. Download and extract the data, then place `CAM-02-SRV-lvm3.csv` in `tutorials/`.
2. Install the packages (Python 3.11):
   ```
   py -m pip install pandas plotly
   ```
3. From the repo root, run in order:
   ```
   py tutorials/0_checkdataset.py
   py tutorials/1_drawthepicture.py
   py tutorials/2_ResponseTime-Investigation.py
   py tutorials/3_Storage-Access-Patterns.py
   py tutorials/4_Write-Read-By-Day.py
   ```

| Script | Contents | Output |
|---|---|---|
| `0_checkdataset.py` | Checks record count, time range, and basic statistics | Terminal text |
| `1_drawthepicture.py` | Read/write ratio, request size, response time series | `chart_1`–`chart_3` |
| `2_ResponseTime-Investigation.py` | Response time analysis | `chart_4`, `chart_5` |
| `3_Storage-Access-Patterns.py` | Access pattern analysis | `chart_6`, `chart_7` |
| `4_Write-Read-By-Day.py` | Read/write requests per UTC day and per hour (`TZ_HOURS` sets the time zone) | `chart_8`, `chart_9`, terminal text |

Charts are saved in `assets/`; download them and open in a browser. Some charts use sampled data.


https://cyancheng95.github.io/block-I-O-respond-project-team4/assets/ChartCollections.html



## Results

### Response Time (ms)

| Type | Median | Mean | p95 | p99 | Max |
|---|---|---|---|---|---|
| Read | 0.106 | 0.484 | 1.309 | 9.374 | 175.374 |
| Write | 0.194 | 0.582 | 4.570 | 6.059 | 7.542 |

Reads have a lower median and p95 than writes, but a higher p99 and maximum, showing a clear long-tail latency in a small number of read requests.

### Access Patterns

- Fully sequential access: 18.13%
- Offset difference between consecutive requests: median 64 KiB, 75% within 184 KiB, indicating some spatial locality
- Mean difference is about 2.85 GB, skewed by a few long-distance jumps

These results represent only the single disk used in this project and cannot be generalized to the whole dataset.

### Requests per Day (UTC)

| Date | Weekday | Hours covered | Writes | Writes per hour | Reads |
|---|---|---|---|---|---|
| 2007-02-22 | Thu | 7 | 1,872 | 267 | 1,926 |
| 2007-02-23 | Fri | 24 | 16,041 | 668 | 603,031 |
| 2007-02-24 | Sat | 24 | 186 | 8 | 8,035 |
| 2007-02-25 | Sun | 24 | 87 | 4 | 7,244 |
| **2007-02-26** | **Mon** | 24 | **44,728** | **1,864** | 164,431 |
| 2007-02-27 | Tue | 24 | 26,543 | 1,106 | 66,701 |
| 2007-02-28 | Wed | 24 | 16,057 | 669 | 1,250,541 |
| 2007-03-01 | Thu | 17 | 10,827 | 637 | 26,394 |

Writes were most frequent on 2007-02-26 (Monday): 44,728 writes, 38.4% of all writes. Reads peaked on 2007-02-28 (1,250,541 reads, 58.8% of all reads). The first and last day cover only 7 and 17 hours of the trace, so the per-hour average is the fairer comparison; the weekend has almost no writes.

## Project Structure

```
.
├── README.md
├── .gitignore
├── assets/       # Charts and field reference table
└── tutorials/    # Analysis scripts (data files kept locally only)
```

## References

- Narayanan, D., Donnelly, A., Rowstron, A. *Write Off-Loading: Practical Power Management for Enterprise Storage.* FAST '08. [PDF](https://www.usenix.org/legacy/event/fast08/tech/full_papers/narayanan/narayanan.pdf)
- Format reference: [cacheMon/cache_dataset](https://github.com/cacheMon/cache_dataset)
