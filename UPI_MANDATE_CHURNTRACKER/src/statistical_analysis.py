"""
statistical_analysis.py
=======================
Phase 3 — Comprehensive Statistical Analysis
Customer Churn Analytics Project

Reads the cleaned dataset, performs all statistical analyses documented in Plan.md,
and saves summary CSVs to the reports/ directory.

Run from the project root:
    python src/statistical_analysis.py
"""

import pandas as pd
import numpy as np
from scipy import stats
import os
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────
# PATH SETUP
# ─────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned",  "Telco-Customer-Churn-Cleaned.csv")
REPORTS_DIR  = os.path.join(PROJECT_ROOT, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

def sep(title):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)

def save_report(df_report, filename, label):
    path = os.path.join(REPORTS_DIR, filename)
    df_report.to_csv(path, index=True)
    print(f"  Saved: reports/{filename}  ({len(df_report)} rows)")

# ─────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────
sep("LOADING CLEANED DATASET")
df = pd.read_csv(CLEANED_PATH)
print(f"  Rows: {len(df):,}  |  Columns: {df.shape[1]}")

# Ensure types
df["TotalCharges"]  = pd.to_numeric(df["TotalCharges"],  errors="coerce")
df["MonthlyCharges"]= pd.to_numeric(df["MonthlyCharges"], errors="coerce")
df["tenure"]        = pd.to_numeric(df["tenure"],         errors="coerce")
df["Churn_Binary"]  = (df["Churn"] == "Yes").astype(int)

churned     = df[df["Churn"] == "Yes"].copy()
not_churned = df[df["Churn"] == "No"].copy()

# ─────────────────────────────────────────────────────────────
# A — CUSTOMER CHURN STATISTICS
# ─────────────────────────────────────────────────────────────
sep("A — CUSTOMER CHURN STATISTICS")

total      = len(df)
n_churned  = len(churned)
n_retained = len(not_churned)
churn_pct  = n_churned  / total * 100
retain_pct = n_retained / total * 100

print(f"  Total customers      : {total:,}")
print(f"  Churned customers    : {n_churned:,}  ({churn_pct:.1f}%)")
print(f"  Retained customers   : {n_retained:,}  ({retain_pct:.1f}%)")

overview = pd.DataFrame({
    "Metric": ["Total Customers", "Churned", "Retained", "Churn Rate (%)", "Retention Rate (%)"],
    "Value":  [total, n_churned, n_retained, round(churn_pct, 2), round(retain_pct, 2)]
})
save_report(overview.set_index("Metric"), "churn_overview.csv", "Churn Overview")

# ─────────────────────────────────────────────────────────────
# B — CONTRACT ANALYSIS
# ─────────────────────────────────────────────────────────────
sep("B — CONTRACT ANALYSIS")

contract_grp = df.groupby("Contract").agg(
    Total_Customers    = ("customerID", "count"),
    Churned_Count      = ("Churn_Binary", "sum"),
    Retained_Count     = ("Churn_Binary", lambda x: (x == 0).sum()),
    Churn_Rate_Pct     = ("Churn_Binary", lambda x: round(x.mean() * 100, 1))
).reset_index()
print(contract_grp.to_string(index=False))
save_report(contract_grp.set_index("Contract"), "contract_analysis.csv", "Contract Analysis")

# Chi-square: Contract vs Churn
contingency_contract = pd.crosstab(df["Contract"], df["Churn"])
chi2, p, dof, expected = stats.chi2_contingency(contingency_contract)
print(f"\n  Chi-square test — Contract vs Churn:")
print(f"    chi2 = {chi2:.4f},  p = {p:.6f},  df = {dof}")
print(f"    Interpretation: {'Statistically significant association (p<0.05)' if p < 0.05 else 'No significant association'}")

# ─────────────────────────────────────────────────────────────
# C — PAYMENT METHOD ANALYSIS
# ─────────────────────────────────────────────────────────────
sep("C — PAYMENT METHOD ANALYSIS")

payment_grp = df.groupby("PaymentMethod").agg(
    Total_Customers = ("customerID", "count"),
    Churned_Count   = ("Churn_Binary", "sum"),
    Churn_Rate_Pct  = ("Churn_Binary", lambda x: round(x.mean() * 100, 1))
).reset_index().sort_values("Churn_Rate_Pct", ascending=False)
print(payment_grp.to_string(index=False))
save_report(payment_grp.set_index("PaymentMethod"), "payment_analysis.csv", "Payment Analysis")

chi2_pay, p_pay, dof_pay, _ = stats.chi2_contingency(pd.crosstab(df["PaymentMethod"], df["Churn"]))
print(f"\n  Chi-square test — PaymentMethod vs Churn:")
print(f"    chi2 = {chi2_pay:.4f},  p = {p_pay:.6f}")
print(f"    Interpretation: {'Statistically significant association (p<0.05)' if p_pay < 0.05 else 'No significant association'}")

# ─────────────────────────────────────────────────────────────
# D — TENURE ANALYSIS
# ─────────────────────────────────────────────────────────────
sep("D — TENURE ANALYSIS")

avg_tenure_churned  = churned["tenure"].mean()
avg_tenure_retained = not_churned["tenure"].mean()
med_tenure_churned  = churned["tenure"].median()
med_tenure_retained = not_churned["tenure"].median()

print(f"  Average tenure — churned  : {avg_tenure_churned:.1f} months")
print(f"  Average tenure — retained : {avg_tenure_retained:.1f} months")
print(f"  Median  tenure — churned  : {med_tenure_churned:.0f} months")
print(f"  Median  tenure — retained : {med_tenure_retained:.0f} months")

# Check normality (Shapiro-Wilk on a 500-row sample to stay within limit)
sample_c = churned["tenure"].sample(min(500, len(churned)), random_state=42)
sample_r = not_churned["tenure"].sample(min(500, len(not_churned)), random_state=42)
_, p_norm_c = stats.shapiro(sample_c)
_, p_norm_r = stats.shapiro(sample_r)
print(f"\n  Shapiro-Wilk normality (sample of 500):")
print(f"    Churned   p = {p_norm_c:.6f} ({'NOT normal' if p_norm_c < 0.05 else 'Normal'})")
print(f"    Retained  p = {p_norm_r:.6f} ({'NOT normal' if p_norm_r < 0.05 else 'Normal'})")

# Use Mann-Whitney U (non-parametric) since tenure is not normally distributed
u_stat, p_mw = stats.mannwhitneyu(churned["tenure"], not_churned["tenure"], alternative="two-sided")
print(f"\n  Mann-Whitney U test — Tenure (Churned vs Retained):")
print(f"    U = {u_stat:.0f},  p = {p_mw:.6e}")
print(f"    Interpretation: {'Significant difference in tenure distributions (p<0.05)' if p_mw < 0.05 else 'No significant difference'}")

# Early churn (tenure <= 9 months — 25th percentile)
early_pct = (churned["tenure"] <= 9).mean() * 100
print(f"\n  Churned customers with tenure <= 9 months: {(churned['tenure'] <= 9).sum():,}  ({early_pct:.1f}% of churned)")

tenure_summary = pd.DataFrame({
    "Metric": [
        "Avg Tenure Churned (months)", "Avg Tenure Retained (months)",
        "Median Tenure Churned (months)", "Median Tenure Retained (months)",
        "Mann-Whitney U", "P-value (Mann-Whitney)",
        "Early Churn (<=9m) among Churned (%)"
    ],
    "Value": [
        round(avg_tenure_churned, 1), round(avg_tenure_retained, 1),
        int(med_tenure_churned), int(med_tenure_retained),
        round(u_stat, 0), round(p_mw, 8),
        round(early_pct, 1)
    ]
})
save_report(tenure_summary.set_index("Metric"), "tenure_analysis.csv", "Tenure Analysis")

# ─────────────────────────────────────────────────────────────
# E — MONTHLY CHARGES ANALYSIS
# ─────────────────────────────────────────────────────────────
sep("E — MONTHLY CHARGES ANALYSIS")

avg_mc_all      = df["MonthlyCharges"].mean()
avg_mc_churned  = churned["MonthlyCharges"].mean()
avg_mc_retained = not_churned["MonthlyCharges"].mean()

print(f"  Average MonthlyCharges — all      : ${avg_mc_all:.2f}")
print(f"  Average MonthlyCharges — churned  : ${avg_mc_churned:.2f}")
print(f"  Average MonthlyCharges — retained : ${avg_mc_retained:.2f}")

# Descriptive stats by churn group
mc_desc = df.groupby("Churn")["MonthlyCharges"].describe().round(2)
print(f"\n  Descriptive stats:\n{mc_desc.to_string()}")

# Mann-Whitney U
u_mc, p_mc = stats.mannwhitneyu(churned["MonthlyCharges"], not_churned["MonthlyCharges"], alternative="two-sided")
print(f"\n  Mann-Whitney U — MonthlyCharges (Churned vs Retained):")
print(f"    U = {u_mc:.0f},  p = {p_mc:.6e}")
print(f"    Interpretation: {'Significant difference in charge distributions (p<0.05)' if p_mc < 0.05 else 'No significant difference'}")

# Churn rate by Charges_Tier
if "Charges_Tier" in df.columns:
    charges_tier_grp = df.groupby("Charges_Tier", observed=True).agg(
        Total     = ("Churn_Binary", "count"),
        Churned   = ("Churn_Binary", "sum"),
        Churn_Rate= ("Churn_Binary", lambda x: round(x.mean() * 100, 1))
    )
    print(f"\n  Churn rate by Charges_Tier:\n{charges_tier_grp.to_string()}")

mc_summary = pd.DataFrame({
    "Metric": [
        "Avg MonthlyCharges All", "Avg MonthlyCharges Churned",
        "Avg MonthlyCharges Retained", "Mann-Whitney U", "P-value"
    ],
    "Value": [
        round(avg_mc_all, 2), round(avg_mc_churned, 2),
        round(avg_mc_retained, 2), round(u_mc, 0), round(p_mc, 8)
    ]
})
save_report(mc_summary.set_index("Metric"), "monthly_charges_analysis.csv", "Monthly Charges")

# ─────────────────────────────────────────────────────────────
# F — SERVICE ANALYSIS
# ─────────────────────────────────────────────────────────────
sep("F — SERVICE ANALYSIS")

service_cols = ["InternetService", "TechSupport", "OnlineSecurity", "OnlineBackup"]
service_records = []

for col in service_cols:
    grp = df.groupby(col).agg(
        Total      = ("Churn_Binary", "count"),
        Churned    = ("Churn_Binary", "sum"),
        Churn_Rate = ("Churn_Binary", lambda x: round(x.mean() * 100, 1))
    ).reset_index()
    grp.insert(0, "Service_Column", col)
    service_records.append(grp)

    chi2_s, p_s, dof_s, _ = stats.chi2_contingency(pd.crosstab(df[col], df["Churn"]))
    print(f"\n  {col}:")
    print(grp.to_string(index=False))
    print(f"    Chi-square: chi2={chi2_s:.4f}, p={p_s:.6f} "
          f"({'Significant' if p_s < 0.05 else 'Not significant'})")

service_df = pd.concat(service_records, ignore_index=True)
save_report(service_df.set_index("Service_Column"), "service_analysis.csv", "Service Analysis")

# ─────────────────────────────────────────────────────────────
# G — CORRELATION ANALYSIS (NUMERIC COLUMNS)
# ─────────────────────────────────────────────────────────────
sep("G — CORRELATION ANALYSIS")

numeric_cols = ["tenure", "MonthlyCharges", "TotalCharges", "Churn_Binary"]
corr_matrix = df[numeric_cols].corr(method="pearson").round(3)
print(corr_matrix.to_string())
save_report(corr_matrix, "correlation_matrix.csv", "Correlation Matrix")

# ─────────────────────────────────────────────────────────────
# H — HYPOTHESIS TEST RESULTS SUMMARY
# ─────────────────────────────────────────────────────────────
sep("H — HYPOTHESIS TEST RESULTS SUMMARY")

tests = [
    ("Contract vs Churn",        "Chi-square",     chi2,     p,     dof,     "Statistically significant" if p     < 0.05 else "Not significant"),
    ("PaymentMethod vs Churn",   "Chi-square",     chi2_pay, p_pay, dof_pay, "Statistically significant" if p_pay < 0.05 else "Not significant"),
    ("Tenure: Churned vs Retained", "Mann-Whitney U", u_stat, p_mw, "-",  "Statistically significant" if p_mw  < 0.05 else "Not significant"),
    ("MonthlyCharges: Churned vs Retained", "Mann-Whitney U", u_mc, p_mc, "-", "Statistically significant" if p_mc < 0.05 else "Not significant"),
]

test_df = pd.DataFrame(tests, columns=["Test", "Method", "Statistic", "P_Value", "DF", "Conclusion"])
print(test_df.to_string(index=False))
save_report(test_df.set_index("Test"), "hypothesis_test_results.csv", "Hypothesis Tests")

# Chi-square tests for each service column
service_chi2_records = []
for col in service_cols:
    ct = pd.crosstab(df[col], df["Churn"])
    c2, pv, d, _ = stats.chi2_contingency(ct)
    service_chi2_records.append({
        "Test": f"{col} vs Churn", "Method": "Chi-square",
        "Statistic": round(c2, 4), "P_Value": round(pv, 6), "DF": d,
        "Conclusion": "Statistically significant" if pv < 0.05 else "Not significant"
    })
svc_test_df = pd.DataFrame(service_chi2_records).set_index("Test")
# Append to hypothesis file
all_tests = pd.concat([test_df.set_index("Test"), svc_test_df])
all_tests.to_csv(os.path.join(REPORTS_DIR, "hypothesis_test_results.csv"))
print(f"\n  Appended service chi-square results. Full file: reports/hypothesis_test_results.csv")

# ─────────────────────────────────────────────────────────────
# I — DESCRIPTIVE STATISTICS TABLE
# ─────────────────────────────────────────────────────────────
sep("I — DESCRIPTIVE STATISTICS")

desc = df[["tenure", "MonthlyCharges", "TotalCharges"]].describe().round(2)
print(desc.to_string())
save_report(desc, "descriptive_statistics.csv", "Descriptive Statistics")

print("\n  Statistical analysis complete.")
print(f"  All reports saved to: {REPORTS_DIR}")
