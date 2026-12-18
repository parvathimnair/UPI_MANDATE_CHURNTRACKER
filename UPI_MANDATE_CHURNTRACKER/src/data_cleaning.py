"""
data_cleaning.py
================
Phase 2 — Dataset Inspection and Cleaning
Customer Churn Analytics Project

Reads the enhanced dataset, performs all cleaning steps documented in Plan.md,
and saves the cleaned, analysis-ready dataset to data/cleaned/.

Run from the project root:
    python src/data_cleaning.py
"""

import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────────────────────────
# PATH SETUP
# ─────────────────────────────────────────────────────────────
# __file__ is src/data_cleaning.py — project root is one level up
PROJECT_ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENHANCED_PATH = os.path.join(PROJECT_ROOT, "data", "enhanced", "Telco-Customer-Churn-Enhanced.csv")
CLEANED_PATH  = os.path.join(PROJECT_ROOT, "data", "cleaned",  "Telco-Customer-Churn-Cleaned.csv")

def separator(title):
    print("\n" + "=" * 65)
    print(f"  {title}")
    print("=" * 65)

# ─────────────────────────────────────────────────────────────
# STEP 1 — LOAD ENHANCED DATASET
# ─────────────────────────────────────────────────────────────
separator("STEP 1 — Loading enhanced dataset")

df = pd.read_csv(ENHANCED_PATH)
print(f"  Rows    : {len(df):,}")
print(f"  Columns : {df.shape[1]}")
print(f"  Columns : {list(df.columns)}")

cleaning_log = []   # collect every cleaning action taken

# ─────────────────────────────────────────────────────────────
# STEP 2 — DIMENSION AND DTYPE INSPECTION
# ─────────────────────────────────────────────────────────────
separator("STEP 2 — Data types")
print(df.dtypes.to_string())

# ─────────────────────────────────────────────────────────────
# STEP 3 — MISSING VALUE ANALYSIS
# ─────────────────────────────────────────────────────────────
separator("STEP 3 — Missing values (before cleaning)")

# TotalCharges arrives as object/string from raw CSV — coerce to numeric
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

missing = df.isnull().sum()
missing_nonzero = missing[missing > 0]
print(missing_nonzero.to_string() if not missing_nonzero.empty else "  None found.")

# Inspect the 11 affected rows
bad_tc = df[df["TotalCharges"].isnull()]
print(f"\n  Rows with missing TotalCharges: {len(bad_tc)}")
print(bad_tc[["customerID", "tenure", "MonthlyCharges", "TotalCharges", "Churn"]].to_string(index=False))

# Imputation: TotalCharges = MonthlyCharges × tenure (safe because tenure > 0 for these rows)
# If tenure == 0 we set TotalCharges = 0.
mask_missing = df["TotalCharges"].isnull()
df.loc[mask_missing, "TotalCharges"] = (
    df.loc[mask_missing, "MonthlyCharges"] * df.loc[mask_missing, "tenure"]
).round(2)
cleaning_log.append(
    f"Imputed {mask_missing.sum()} missing TotalCharges values using MonthlyCharges * tenure."
)
print(f"\n  After imputation — missing TotalCharges: {df['TotalCharges'].isnull().sum()}")

# ─────────────────────────────────────────────────────────────
# STEP 4 — DUPLICATE RECORD IDENTIFICATION
# ─────────────────────────────────────────────────────────────
separator("STEP 4 — Duplicate records")
dupes = df.duplicated().sum()
print(f"  Fully duplicate rows: {dupes}")
if dupes > 0:
    df.drop_duplicates(inplace=True)
    cleaning_log.append(f"Removed {dupes} fully duplicate rows.")
else:
    print("  No duplicate rows found — no action taken.")

# ─────────────────────────────────────────────────────────────
# STEP 5 — INCONSISTENT CATEGORY VALUES
# ─────────────────────────────────────────────────────────────
separator("STEP 5 — Categorical value audit")

categorical_cols = [
    "gender", "Partner", "Dependents", "PhoneService", "MultipleLines",
    "InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection",
    "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
    "PaperlessBilling", "PaymentMethod", "Churn"
]

for col in categorical_cols:
    vals = df[col].value_counts(dropna=False)
    # Strip leading/trailing whitespace and standardise casing (title case preserved)
    df[col] = df[col].astype(str).str.strip()
    print(f"  {col:20s}: {list(df[col].unique())}")

cleaning_log.append("Stripped leading/trailing whitespace from all categorical columns.")

# ─────────────────────────────────────────────────────────────
# STEP 6 — INVALID NUMERICAL VALUES
# ─────────────────────────────────────────────────────────────
separator("STEP 6 — Numerical value validation")

print(f"  tenure         — min: {df['tenure'].min()},  max: {df['tenure'].max()}")
print(f"  MonthlyCharges — min: {df['MonthlyCharges'].min():.2f},  max: {df['MonthlyCharges'].max():.2f}")
print(f"  TotalCharges   — min: {df['TotalCharges'].min():.2f},  max: {df['TotalCharges'].max():.2f}")

# Flag negative or obviously erroneous values
neg_tenure  = (df["tenure"] < 0).sum()
neg_monthly = (df["MonthlyCharges"] <= 0).sum()
neg_total   = (df["TotalCharges"] < 0).sum()
print(f"\n  Negative tenure        : {neg_tenure}")
print(f"  Zero/negative monthly  : {neg_monthly}")
print(f"  Negative TotalCharges  : {neg_total}")
if neg_tenure + neg_monthly + neg_total == 0:
    print("  All numerical values are within expected ranges.")

# ─────────────────────────────────────────────────────────────
# STEP 7 — TOTALCHARGES CONSISTENCY CHECK
# ─────────────────────────────────────────────────────────────
separator("STEP 7 — TotalCharges consistency check")

# Expected TotalCharges ≈ MonthlyCharges × tenure (within a reasonable tolerance)
# Note: TotalCharges reflects the ENTIRE customer lifetime, charges may change over time,
# so we only flag rows where TotalCharges differs from the product by more than 50%.
df["_expected_tc"] = df["MonthlyCharges"] * df["tenure"]
# Avoid division-by-zero for tenure=0
nonzero = df["_expected_tc"] > 0
pct_diff = abs(df.loc[nonzero, "TotalCharges"] - df.loc[nonzero, "_expected_tc"]) / df.loc[nonzero, "_expected_tc"]
large_diff = (pct_diff > 0.50).sum()
print(f"  Rows where TotalCharges differs >50% from MonthlyCharges×tenure: {large_diff}")
print("  (Expected — charges may vary over a customer's lifetime.)")
df = df.drop(columns=["_expected_tc"])

# ─────────────────────────────────────────────────────────────
# STEP 8 — CHURN COLUMN VALIDATION
# ─────────────────────────────────────────────────────────────
separator("STEP 8 — Churn column validation")

churn_vals = df["Churn"].unique()
print(f"  Unique Churn values: {churn_vals}")
unexpected = set(churn_vals) - {"Yes", "No"}
if unexpected:
    print(f"  UNEXPECTED values found: {unexpected}")
else:
    print("  Churn column contains only 'Yes' and 'No'. OK.")

churn_counts = df["Churn"].value_counts()
print(f"\n  Churn = Yes : {churn_counts.get('Yes', 0):,}")
print(f"  Churn = No  : {churn_counts.get('No',  0):,}")
print(f"  Churn rate  : {churn_counts.get('Yes', 0) / len(df) * 100:.1f}%")

# ─────────────────────────────────────────────────────────────
# STEP 9 — DERIVED COLUMN VALIDATION
# ─────────────────────────────────────────────────────────────
separator("STEP 9 — Churn_Reason and Contributing_Factors validation")

churned     = df[df["Churn"] == "Yes"]
not_churned = df[df["Churn"] == "No"]

cr_null  = df["Churn_Reason"].isnull().sum()
cf_null  = df["Contributing_Factors"].isnull().sum()
print(f"  Missing Churn_Reason        : {cr_null}")
print(f"  Missing Contributing_Factors: {cf_null}")

cr_na_ok = (not_churned["Churn_Reason"] == "Not Applicable").all()
cf_nf_ok = (not_churned["Contributing_Factors"] == "No Factors").all()
print(f"\n  Non-churned Churn_Reason = 'Not Applicable' : {cr_na_ok}")
print(f"  Non-churned Contributing_Factors = 'No Factors' : {cf_nf_ok}")

cr_unknown = (churned["Churn_Reason"] == "Unknown").sum()
print(f"\n  Churned customers with Churn_Reason = 'Unknown' : {cr_unknown}")
print(f"\n  Churn_Reason categories:\n{churned['Churn_Reason'].value_counts().to_string()}")

# ─────────────────────────────────────────────────────────────
# STEP 10 — FEATURE ENGINEERING FOR CLEANED DATASET
# ─────────────────────────────────────────────────────────────
separator("STEP 10 — Feature engineering (derived columns)")

# 10a. SeniorCitizen_Label — readable Yes/No label
df["SeniorCitizen_Label"] = df["SeniorCitizen"].map({1: "Yes", 0: "No"})
print("  Added: SeniorCitizen_Label")

# 10b. Churn_Binary — 1 for churned, 0 for retained (useful for numeric aggregations)
df["Churn_Binary"] = (df["Churn"] == "Yes").astype(int)
print("  Added: Churn_Binary")

# 10c. Tenure_Group — binned tenure bands
tenure_bins   = [0, 12, 24, 48, df["tenure"].max() + 1]
tenure_labels = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]
df["Tenure_Group"] = pd.cut(df["tenure"], bins=tenure_bins, labels=tenure_labels, right=True)
print("  Added: Tenure_Group")

# 10d. Charges_Tier — binned monthly charge bands using data-driven boundaries
q33 = df["MonthlyCharges"].quantile(0.33)
q66 = df["MonthlyCharges"].quantile(0.66)
charges_bins   = [0, q33, q66, df["MonthlyCharges"].max() + 1]
charges_labels = ["Low", "Medium", "High"]
df["Charges_Tier"] = pd.cut(df["MonthlyCharges"], bins=charges_bins, labels=charges_labels, right=True)
print(f"  Added: Charges_Tier  (Low <=${q33:.2f}, Medium <=${q66:.2f}, High >${q66:.2f})")

# 10e. Factor_Count — number of contributing factors per churned customer
def count_factors(val):
    if pd.isna(val) or val in ("No Factors", "Unknown", "Not Applicable"):
        return 0
    return len(str(val).split(" | "))

df["Factor_Count"] = df["Contributing_Factors"].apply(count_factors)
print("  Added: Factor_Count")

cleaning_log.append("Added 5 derived feature columns: SeniorCitizen_Label, Churn_Binary, Tenure_Group, Charges_Tier, Factor_Count.")

# ─────────────────────────────────────────────────────────────
# STEP 11 — SAVE CLEANED DATASET
# ─────────────────────────────────────────────────────────────
separator("STEP 11 — Saving cleaned dataset")

df.to_csv(CLEANED_PATH, index=False)
print(f"  Saved to : {CLEANED_PATH}")
print(f"  Rows     : {len(df):,}")
print(f"  Columns  : {df.shape[1]}")

# ─────────────────────────────────────────────────────────────
# STEP 12 — CLEANING LOG SUMMARY
# ─────────────────────────────────────────────────────────────
separator("STEP 12 — Cleaning log summary")
for i, entry in enumerate(cleaning_log, 1):
    print(f"  {i}. {entry}")

print("\n  Data cleaning complete.")
print(f"  Cleaned dataset: {CLEANED_PATH}")
