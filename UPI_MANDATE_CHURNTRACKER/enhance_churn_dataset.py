"""
enhance_churn_dataset.py
------------------------
Reads Telco-Customer-Churn.csv, derives data-driven classification thresholds,
adds two new columns (Churn_Reason, Contributing_Factors) to every record,
and saves the result as Telco-Customer-Churn-Enhanced.csv.

Classification applies ONLY to churned customers (Churn == 'Yes').
Non-churned customers receive 'Not Applicable' and 'None' respectively.
All classifications are labelled as *potential contributing factors* only —
not confirmed cancellation reasons.
"""

import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────────────────────────
# 1. LOAD THE DATASET
# ─────────────────────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
input_path  = os.path.join(script_dir, "Telco-Customer-Churn.csv")
output_path = os.path.join(script_dir, "Telco-Customer-Churn-Enhanced.csv")

print("=" * 65)
print("STEP 1 — Loading dataset")
print("=" * 65)

df = pd.read_csv(input_path)
original_rows = len(df)
original_cols = df.shape[1]

print(f"  Rows loaded     : {original_rows:,}")
print(f"  Columns loaded  : {original_cols}")
print(f"\n  Column names:\n  {list(df.columns)}\n")

# ─────────────────────────────────────────────────────────────
# 2. DATA INSPECTION
# ─────────────────────────────────────────────────────────────
print("=" * 65)
print("STEP 2 — Data inspection")
print("=" * 65)

# TotalCharges is stored as string in the raw CSV (some spaces)
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

missing = df.isnull().sum()
missing_nonzero = missing[missing > 0]
if missing_nonzero.empty:
    print("  No missing values found (after coercing TotalCharges).")
else:
    print("  Missing values:\n", missing_nonzero)

churn_counts = df["Churn"].value_counts()
print(f"\n  Churn distribution:\n{churn_counts.to_string()}")
print(f"\n  Overall churn rate: "
      f"{churn_counts.get('Yes', 0) / len(df) * 100:.1f}%")

# ─────────────────────────────────────────────────────────────
# 3. DATA-DRIVEN THRESHOLDS
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 3 — Calculating data-driven thresholds")
print("=" * 65)

churned     = df[df["Churn"] == "Yes"]
not_churned = df[df["Churn"] == "No"]

# --- MonthlyCharges threshold ---
# Use the 75th percentile of ALL customers as "relatively high charges"
monthly_q75 = df["MonthlyCharges"].quantile(0.75)
print(f"  MonthlyCharges 75th-percentile (all customers) : ${monthly_q75:.2f}")
print(f"  MonthlyCharges mean for churned  : ${churned['MonthlyCharges'].mean():.2f}")
print(f"  MonthlyCharges mean for retained : ${not_churned['MonthlyCharges'].mean():.2f}")

# --- Tenure threshold ---
# Early-churn threshold = 25th percentile of ALL customer tenures
tenure_q25 = df["tenure"].quantile(0.25)
print(f"\n  Tenure 25th-percentile (all customers)  : {tenure_q25:.0f} months")
print(f"  Tenure median for churned  : {churned['tenure'].median():.0f} months")
print(f"  Tenure median for retained : {not_churned['tenure'].median():.0f} months")

# --- Payment method churn rate ---
pay_churn = (
    df.groupby("PaymentMethod")["Churn"]
    .apply(lambda x: (x == "Yes").sum() / len(x) * 100)
    .round(1)
)
print(f"\n  Churn rate by PaymentMethod (%):\n{pay_churn.to_string()}")

# --- Contract churn rate ---
contract_churn = (
    df.groupby("Contract")["Churn"]
    .apply(lambda x: (x == "Yes").sum() / len(x) * 100)
    .round(1)
)
print(f"\n  Churn rate by Contract (%):\n{contract_churn.to_string()}")

# --- Internet service churn rate ---
isp_churn = (
    df.groupby("InternetService")["Churn"]
    .apply(lambda x: (x == "Yes").sum() / len(x) * 100)
    .round(1)
)
print(f"\n  Churn rate by InternetService (%):\n{isp_churn.to_string()}")

# ─────────────────────────────────────────────────────────────
# 4. CLASSIFICATION FUNCTION
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 4 — Applying classification logic")
print("=" * 65)

# Priority-ordered reason codes — the first matching code becomes Churn_Reason
REASON_PRIORITY = [
    "Electronic Check Payment",
    "Month-to-Month Contract",
    "One-Year Contract",
    "High Monthly Charges",
    "Short Tenure",
    "No Tech Support",
    "No Online Security",
    "Fiber Optic Internet",
    "DSL Internet",
    "No Internet Service",
]

def classify_churn(row):
    """
    Returns (Churn_Reason, Contributing_Factors) for a single customer row.

    Churn_Reason        — a single concise category label (the top-priority factor)
    Contributing_Factors— pipe-separated list of all applicable factor labels

    For non-churned customers: ('Not Applicable', 'N/A')
    All classifications are potential contributing factors only.
    """
    if row["Churn"] != "Yes":
        return "Not Applicable", "No Factors"

    flags = set()   # collect applicable reason codes

    # 1. Payment-related risk
    if row["PaymentMethod"] == "Electronic check":
        flags.add("Electronic Check Payment")

    # 2. Contract-related risk
    contract = row["Contract"]
    if contract == "Month-to-month":
        flags.add("Month-to-Month Contract")
    elif contract == "One year":
        flags.add("One-Year Contract")
    # Two-year = lowest churn tier; not flagged as a risk factor

    # 3. Pricing-related risk
    if row["MonthlyCharges"] > monthly_q75:
        flags.add("High Monthly Charges")

    # 4. Early churn (short tenure)
    if row["tenure"] <= tenure_q25:
        flags.add("Short Tenure")

    # 5. Technical support gap
    if row["TechSupport"] == "No":
        flags.add("No Tech Support")

    # 6. Security gap
    if row["OnlineSecurity"] == "No":
        flags.add("No Online Security")

    # 7. Internet service type
    isp = row["InternetService"]
    if isp == "Fiber optic":
        flags.add("Fiber Optic Internet")
    elif isp == "DSL":
        flags.add("DSL Internet")
    elif isp == "No":
        flags.add("No Internet Service")

    if not flags:
        return "Unknown", "Unknown"

    # Churn_Reason = highest-priority flag present
    reason = next((r for r in REASON_PRIORITY if r in flags), list(flags)[0])

    # Contributing_Factors = all flags in priority order, pipe-separated
    ordered = [r for r in REASON_PRIORITY if r in flags]
    contributing = " | ".join(ordered)

    return reason, contributing


# Apply row-by-row
print("  Classifying all customers …", end=" ")
df[["Churn_Reason", "Contributing_Factors"]] = df.apply(
    classify_churn, axis=1, result_type="expand"
)
print("done.")

# ─────────────────────────────────────────────────────────────
# 5. SAVE THE ENHANCED DATASET
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 5 — Saving enhanced dataset")
print("=" * 65)

df.to_csv(output_path, index=False)
print(f"  Saved to: {output_path}")

# ─────────────────────────────────────────────────────────────
# 6. VALIDATION
# ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("STEP 6 — Validation")
print("=" * 65)

df_check = pd.read_csv(output_path)
print(f"  Original row count   : {original_rows:,}")
print(f"  Enhanced row count   : {len(df_check):,}  "
      f"{'[MATCH]' if len(df_check) == original_rows else '[MISMATCH]'}")
print(f"  Original col count   : {original_cols}")
print(f"  Enhanced col count   : {df_check.shape[1]}  "
      f"({'[+2 columns OK]' if df_check.shape[1] == original_cols + 2 else '[UNEXPECTED]'})")
print(f"  New columns present  : "
      f"{'Churn_Reason' in df_check.columns and 'Contributing_Factors' in df_check.columns}")

# Check non-churned rows are correctly set
no_churn_ok = (
    (df_check[df_check["Churn"] == "No"]["Churn_Reason"] == "Not Applicable").all() and
    (df_check[df_check["Churn"] == "No"]["Contributing_Factors"] == "No Factors").all()
)
print(f"  Non-churned rows correctly labeled 'Not Applicable' / 'No Factors': {no_churn_ok}")

# Check no nulls in new columns (N/A strings are not NaN)
nulls_cr = df_check["Churn_Reason"].isnull().sum()
nulls_cf = df_check["Contributing_Factors"].isnull().sum()
print(f"  Missing values - Churn_Reason: {nulls_cr},  Contributing_Factors: {nulls_cf}")

print("\n--- Churn_Reason Category Counts (churned customers only) ---")
churned_check = df_check[df_check["Churn"] == "Yes"]
reason_counts = churned_check["Churn_Reason"].value_counts()
print(reason_counts.to_string())

print("\n--- Customers with Multiple Contributing Factors ---")
churned_check = churned_check.copy()
churned_check["factor_count"] = churned_check["Contributing_Factors"].apply(
    lambda x: len(x.split(" | ")) if x not in ("Unknown", "No Factors", "Not Applicable") else 1
)
multi = (churned_check["factor_count"] > 1).sum()
print(f"  Churned customers with 2+ factors : {multi:,} "
      f"({multi / len(churned_check) * 100:.1f}% of churned)")

print("\n--- Sample Records (5 churned + 3 non-churned) ---")
sample_cols = ["customerID", "Contract", "PaymentMethod",
               "MonthlyCharges", "tenure", "Churn",
               "Churn_Reason", "Contributing_Factors"]
churned_sample    = df_check[df_check["Churn"] == "Yes"][sample_cols].head(5)
nonchurned_sample = df_check[df_check["Churn"] == "No"][sample_cols].head(3)
pd.set_option("display.max_colwidth", 60)
print("\nChurned sample rows:")
print(churned_sample.to_string(index=False))
print("\nNon-churned sample rows:")
print(nonchurned_sample.to_string(index=False))

print("\n" + "=" * 65)
print("COMPLETE — Telco-Customer-Churn-Enhanced.csv successfully saved.")
print("=" * 65)
