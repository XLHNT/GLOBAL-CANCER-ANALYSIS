"""Recompute every number in README.md from global_cancer_patients_2015_2024.csv.

Data: Kaggle "Global Cancer Patients 2015-2024" (50,000 rows, 15 columns).
Run:  pip install duckdb
      python analysis/verify_findings.py path/to/global_cancer_patients_2015_2024.csv
"""
import sys
import duckdb

csv = sys.argv[1] if len(sys.argv) > 1 else "data/global_cancer_patients_2015_2024.csv"
db = duckdb.connect()
db.sql(f"CREATE TABLE p AS SELECT * FROM read_csv_auto('{csv}')")


def show(title, sql):
    print(f"\n## {title}")
    rel = db.sql(sql)
    print(" | ".join(rel.columns))
    for row in rel.fetchall():
        print(" | ".join(str(v) for v in row))


show("Overview", """
SELECT COUNT(*) AS patients, COUNT(DISTINCT Patient_ID) AS unique_ids, MIN(Year) AS first_year, MAX(Year) AS last_year,
       COUNT(DISTINCT Country_Region) AS countries, COUNT(DISTINCT Cancer_Type) AS cancer_types,
       SUM((Age IS NULL OR Survival_Years IS NULL OR Treatment_Cost_USD IS NULL)::INT) AS rows_with_nulls
FROM p""")

show("Stage vs outcomes (the plausibility test)", """
SELECT Cancer_Stage, COUNT(*) AS patients, ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS pct,
       ROUND(AVG(Survival_Years),2) AS avg_survival_yrs, ROUND(AVG(Treatment_Cost_USD)) AS avg_cost_usd
FROM p GROUP BY 1 ORDER BY 1""")

show("Cancer type mix", """
SELECT Cancer_Type, COUNT(*) AS patients, ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER (),1) AS pct,
       ROUND(AVG(Survival_Years),2) AS avg_survival_yrs, ROUND(AVG(Treatment_Cost_USD)) AS avg_cost_usd
FROM p GROUP BY 1 ORDER BY 2 DESC""")

show("Cost trend by year", """
SELECT Year, COUNT(*) AS patients, ROUND(AVG(Treatment_Cost_USD)) AS avg_cost_usd
FROM p GROUP BY 1 ORDER BY 1""")

show("Smoking vs survival", """
SELECT CASE WHEN Smoking < 3 THEN '1: low (<3)' WHEN Smoking < 7 THEN '2: mid (3-7)' ELSE '3: heavy (7+)' END AS smoking,
       COUNT(*) AS patients, ROUND(AVG(Survival_Years),2) AS avg_survival_yrs,
       ROUND(AVG(Target_Severity_Score),2) AS avg_severity
FROM p GROUP BY 1 ORDER BY 1""")

show("What the severity score is made of (correlation with severity)", """
SELECT ROUND(CORR(Smoking, Target_Severity_Score),2) AS smoking, ROUND(CORR(Genetic_Risk, Target_Severity_Score),2) AS genetic,
       ROUND(CORR(Air_Pollution, Target_Severity_Score),2) AS air_pollution, ROUND(CORR(Alcohol_Use, Target_Severity_Score),2) AS alcohol,
       ROUND(CORR(Obesity_Level, Target_Severity_Score),2) AS obesity, ROUND(CORR(Treatment_Cost_USD, Target_Severity_Score),2) AS cost,
       ROUND(CORR(Survival_Years, Target_Severity_Score),2) AS survival, ROUND(CORR(Age, Target_Severity_Score),2) AS age
FROM p""")

import numpy as np  # only for the multi-variable fit, which plain SQL can't do in one line

cols = ["Smoking", "Genetic_Risk", "Air_Pollution", "Alcohol_Use", "Obesity_Level", "Treatment_Cost_USD"]
m = np.array(db.sql(f"SELECT {', '.join(cols)}, Target_Severity_Score FROM p").fetchall(), dtype=float)
X = np.column_stack([np.ones(len(m)), m[:, :-1]])
coef, *_ = np.linalg.lstsq(X, m[:, -1], rcond=None)
resid = m[:, -1] - X @ coef
r2 = 1 - resid.var() / m[:, -1].var()
print("\n## Linear fit: severity ~ 5 risk factors + cost")
print(f"r_squared | {r2:.4f}")
print("coefficients | " + ", ".join(f"{c}={v:.4g}" for c, v in zip(["intercept"] + cols, coef)))

assert db.sql("SELECT COUNT(*) FROM p").fetchall()[0][0] == db.sql("SELECT COUNT(DISTINCT Patient_ID) FROM p").fetchall()[0][0]
print("\nself-check passed")
