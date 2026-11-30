# Global Cancer Patients 2015–2024

![SQL](https://img.shields.io/badge/SQL-T--SQL%20%7C%20DuckDB-blue)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![Domain](https://img.shields.io/badge/Domain-Healthcare-green)

I started out asking which cancers, stages and risk factors should drive screening and funding decisions. The data couldn't answer that, and the reason became the project.

**Data:** Kaggle "Global Cancer Patients 2015–2024" (`global_cancer_patients_2015_2024.csv`): 50,000 patients, 10 countries, 8 cancer types, 15 columns (risk factors on 0–10 scales, stage, treatment cost, survival years, severity score). No nulls, no duplicate IDs.

**Tools:** SQL Server (T-SQL), 18 queries in [`Global Cancer Analysis.sql`](Global%20Cancer%20Analysis.sql) (key ones split out in [`sql/`](sql/)); DuckDB + Python in [`analysis/verify_findings.py`](analysis/verify_findings.py) reproduces every number below ([output](results/verified_output.txt)).

![Power BI dashboard](powerbi/dashboard.png)

**Power BI:** open [`powerbi/Cancer Data Audit Dashboard.pbip`](powerbi/Cancer%20Data%20Audit%20Dashboard.pbip) in Power BI Desktop and click **Refresh**. The numbers are embedded in the file, so it needs no data download or connection.

---

## The dataset is synthetic
Before drawing conclusions I compared the data with what real cancer data looks like:

| Check | What real cancer data shows | What this data shows |
|---|---|---|
| Survival by stage | falls steeply from Stage 0 to Stage IV | **4.97–5.04 years at every stage** |
| Cost by stage | rises with stage | **$52,083–$52,708 at every stage** |
| Cancer type mix | lung, breast, colorectal dominate | **every type 12.3–12.8%** |
| Stage mix | skewed by screening programme | **every stage 19.8–20.2%** |
| Cost trend 2015–2024 | rising | **flat ($52.1k–$52.8k)** |
| Smoking vs survival | heavy smokers survive less | **5.01 vs 5.03 years** |

The values look drawn independently and uniformly at random. My first draft of this README made claims like "expand lung cancer capacity" and "stage IV needs earlier screening"; the data supports neither, so I removed them.

## The severity score is a formula
`Target_Severity_Score` is the only column related to anything else. A linear fit reproduces it exactly (**R² = 1.000**):

```
Severity = 2 + 0.20·Smoking + 0.20·Genetic_Risk + 0.15·Air_Pollution
             + 0.15·Alcohol_Use + 0.10·Obesity_Level − 0.00002·Treatment_Cost_USD
```

So "severity" is a weighted score the dataset's author built. Smoking and genetic risk carry the most weight (correlation 0.48 each). Severity is unrelated to survival (0.00) and age (0.00).

A model that "predicts" severity from these columns will look perfect and mean nothing (target leakage). One regression is enough to find this out before building anything.

---

## Repository structure
```
GLOBAL-CANCER-ANALYSIS/
├── Global Cancer Analysis.sql       # all 18 queries (T-SQL)
├── sql/                             # Q1–Q5 and Q18 as standalone files
├── analysis/verify_findings.py      # DuckDB: plausibility audit + severity formula
├── results/verified_output.txt
└── documentation/                   # Data_Dictionary.md, Methodology.md, Query_Index.md
```

## How to reproduce
```
pip install duckdb numpy
python analysis/verify_findings.py path/to/global_cancer_patients_2015_2024.csv
```

## SQL techniques used
CTEs, `LAG`/`LEAD` year-over-year trends, `RANK`/`DENSE_RANK`, confidence intervals for survival, z-score outlier detection, multi-factor risk scores, feature engineering.

---

**Analyst:** Isuekebho Excel · [GitHub](https://github.com/XLHNT)
Other projects: [Credit Risk](https://github.com/XLHNT/credit-risk-analysis) · [MTN Nigeria Churn](https://github.com/XLHNT/MTN-Nigeria-Customer-Churn-Analysis) · [ER Wait Times](https://github.com/XLHNT/ER-Wait-Time-Analysis)
