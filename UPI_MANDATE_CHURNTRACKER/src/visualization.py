"""
visualization.py
================
Phase 5 — Data Visualisation
Customer Churn Analytics Project

Creates all 13 required charts using Matplotlib and Seaborn.
Saves each chart as a PNG file to the visualizations/ directory.

Run from the project root:
    python src/visualization.py
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend — no display needed
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────
# PATH SETUP
# ─────────────────────────────────────────────────────────────
PROJECT_ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH   = os.path.join(PROJECT_ROOT, "data", "cleaned", "Telco-Customer-Churn-Cleaned.csv")
VIZ_DIR        = os.path.join(PROJECT_ROOT, "visualizations")
os.makedirs(VIZ_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────
# GLOBAL STYLE
# ─────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
CHURN_PALETTE = {"Yes": "#e05c5c", "No": "#5b9bd5"}   # red = churned, blue = retained
TITLE_PAD     = 14

def save_fig(filename, dpi=150):
    """Save figure and close it to free memory."""
    path = os.path.join(VIZ_DIR, filename)
    plt.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close()
    print(f"  Saved: visualizations/{filename}")

# ─────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────
print("Loading cleaned dataset...")
df = pd.read_csv(CLEANED_PATH)
df["TotalCharges"]   = pd.to_numeric(df["TotalCharges"],   errors="coerce")
df["MonthlyCharges"] = pd.to_numeric(df["MonthlyCharges"], errors="coerce")
df["tenure"]         = pd.to_numeric(df["tenure"],          errors="coerce")
df["Churn_Binary"]   = (df["Churn"] == "Yes").astype(int)
churned = df[df["Churn"] == "Yes"]
print(f"  Rows: {len(df):,}  |  Churned: {len(churned):,}\n")

# ─────────────────────────────────────────────────────────────
# CHART 01 — Overall Customer Churn Distribution (Pie Chart)
# ─────────────────────────────────────────────────────────────
print("Chart 01 — Overall Churn Distribution")
churn_counts = df["Churn"].value_counts()
fig, ax = plt.subplots(figsize=(6, 6))
wedges, texts, autotexts = ax.pie(
    churn_counts,
    labels=["Retained", "Churned"],
    autopct="%1.1f%%",
    colors=["#5b9bd5", "#e05c5c"],
    startangle=140,
    wedgeprops={"edgecolor": "white", "linewidth": 2}
)
for t in autotexts:
    t.set_fontsize(13)
    t.set_fontweight("bold")
ax.set_title("Overall Customer Churn Distribution\n(7,043 Customers)", fontsize=14, pad=TITLE_PAD)
save_fig("01_churn_distribution_pie.png")

# ─────────────────────────────────────────────────────────────
# CHART 02 — Churn vs Retention Percentage (Bar Chart)
# ─────────────────────────────────────────────────────────────
print("Chart 02 — Churn vs Retention Bar Chart")
pcts = (churn_counts / len(df) * 100).reset_index()
pcts.columns = ["Status", "Percentage"]
fig, ax = plt.subplots(figsize=(6, 5))
bars = ax.bar(pcts["Status"], pcts["Percentage"],
              color=["#e05c5c", "#5b9bd5"], edgecolor="white", width=0.5)
for bar, pct in zip(bars, pcts["Percentage"]):
    ax.text(bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5, f"{pct:.1f}%",
            ha="center", va="bottom", fontsize=12, fontweight="bold")
ax.set_ylim(0, 100)
ax.set_xlabel("Churn Status", fontsize=12)
ax.set_ylabel("Percentage (%)", fontsize=12)
ax.set_title("Customer Churn vs Retention Rate", fontsize=14, pad=TITLE_PAD)
save_fig("02_churn_retention_bar.png")

# ─────────────────────────────────────────────────────────────
# CHART 03 — Churn by Contract Type
# ─────────────────────────────────────────────────────────────
print("Chart 03 — Churn by Contract Type")
contract_churn = df.groupby(["Contract", "Churn"]).size().reset_index(name="Count")
fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=contract_churn, x="Contract", y="Count", hue="Churn",
            palette=CHURN_PALETTE, edgecolor="white", ax=ax)
for bar in ax.patches:
    h = bar.get_height()
    if h > 0:
        ax.text(bar.get_x() + bar.get_width() / 2, h + 10,
                f"{int(h):,}", ha="center", va="bottom", fontsize=9)
ax.set_title("Customer Churn by Contract Type", fontsize=14, pad=TITLE_PAD)
ax.set_xlabel("Contract Type", fontsize=12)
ax.set_ylabel("Number of Customers", fontsize=12)
ax.legend(title="Churn", labels=["No (Retained)", "Yes (Churned)"])
save_fig("03_churn_by_contract.png")

# ─────────────────────────────────────────────────────────────
# CHART 04 — Churn by Payment Method
# ─────────────────────────────────────────────────────────────
print("Chart 04 — Churn by Payment Method")
pay_rate = df.groupby("PaymentMethod")["Churn_Binary"].mean().reset_index()
pay_rate.columns = ["PaymentMethod", "Churn_Rate"]
pay_rate["Churn_Rate"] = pay_rate["Churn_Rate"] * 100
pay_rate = pay_rate.sort_values("Churn_Rate", ascending=True)

fig, ax = plt.subplots(figsize=(9, 5))
colors = ["#e05c5c" if r > 30 else "#5b9bd5" for r in pay_rate["Churn_Rate"]]
bars = ax.barh(pay_rate["PaymentMethod"], pay_rate["Churn_Rate"], color=colors, edgecolor="white")
for bar, rate in zip(bars, pay_rate["Churn_Rate"]):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
            f"{rate:.1f}%", va="center", fontsize=11, fontweight="bold")
ax.set_xlim(0, 55)
ax.set_xlabel("Churn Rate (%)", fontsize=12)
ax.set_title("Churn Rate by Payment Method\n(Red = above 30% churn threshold)", fontsize=13, pad=TITLE_PAD)
save_fig("04_churn_by_payment_method.png")

# ─────────────────────────────────────────────────────────────
# CHART 05 — Churn by Tenure Group
# ─────────────────────────────────────────────────────────────
print("Chart 05 — Churn by Tenure Group")
if "Tenure_Group" not in df.columns:
    bins   = [0, 12, 24, 48, df["tenure"].max() + 1]
    labels = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]
    df["Tenure_Group"] = pd.cut(df["tenure"], bins=bins, labels=labels, right=True)

tenure_churn = df.groupby(["Tenure_Group", "Churn"], observed=True).size().reset_index(name="Count")
fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=tenure_churn, x="Tenure_Group", y="Count", hue="Churn",
            palette=CHURN_PALETTE, edgecolor="white", ax=ax)
ax.set_title("Customer Churn by Tenure Group", fontsize=14, pad=TITLE_PAD)
ax.set_xlabel("Tenure Group", fontsize=12)
ax.set_ylabel("Number of Customers", fontsize=12)
ax.legend(title="Churn")
save_fig("05_churn_by_tenure_group.png")

# ─────────────────────────────────────────────────────────────
# CHART 06 — Churn by Monthly Charges (Boxplot)
# ─────────────────────────────────────────────────────────────
print("Chart 06 — Churn by Monthly Charges (Boxplot)")
fig, ax = plt.subplots(figsize=(7, 5))
sns.boxplot(data=df, x="Churn", y="MonthlyCharges",
            palette=CHURN_PALETTE, width=0.5, linewidth=1.5, ax=ax)
ax.set_title("Monthly Charges Distribution by Churn Status", fontsize=14, pad=TITLE_PAD)
ax.set_xlabel("Churn Status", fontsize=12)
ax.set_ylabel("Monthly Charges (USD)", fontsize=12)
ax.set_xticklabels(["Retained (No)", "Churned (Yes)"])
save_fig("06_monthly_charges_boxplot.png")

# ─────────────────────────────────────────────────────────────
# CHART 07 — Churn by Internet Service
# ─────────────────────────────────────────────────────────────
print("Chart 07 — Churn by Internet Service")
isp_churn = df.groupby(["InternetService", "Churn"]).size().reset_index(name="Count")
fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=isp_churn, x="InternetService", y="Count", hue="Churn",
            palette=CHURN_PALETTE, edgecolor="white", ax=ax)
for bar in ax.patches:
    h = bar.get_height()
    if h > 0:
        ax.text(bar.get_x() + bar.get_width() / 2, h + 10,
                f"{int(h):,}", ha="center", va="bottom", fontsize=9)
ax.set_title("Customer Churn by Internet Service Type", fontsize=14, pad=TITLE_PAD)
ax.set_xlabel("Internet Service", fontsize=12)
ax.set_ylabel("Number of Customers", fontsize=12)
ax.legend(title="Churn")
save_fig("07_churn_by_internet_service.png")

# ─────────────────────────────────────────────────────────────
# CHART 08 — Churn by Technical Support
# ─────────────────────────────────────────────────────────────
print("Chart 08 — Churn by Technical Support")
ts_rate = df.groupby("TechSupport")["Churn_Binary"].mean().reset_index()
ts_rate.columns = ["TechSupport", "Churn_Rate"]
ts_rate["Churn_Rate"] *= 100

fig, ax = plt.subplots(figsize=(7, 5))
colors = ["#e05c5c", "#5b9bd5", "#aaaaaa"][:len(ts_rate)]
bars = ax.bar(ts_rate["TechSupport"], ts_rate["Churn_Rate"],
              color=colors, edgecolor="white", width=0.5)
for bar, rate in zip(bars, ts_rate["Churn_Rate"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f"{rate:.1f}%", ha="center", va="bottom", fontsize=12, fontweight="bold")
ax.set_ylim(0, 55)
ax.set_xlabel("Tech Support Subscription", fontsize=12)
ax.set_ylabel("Churn Rate (%)", fontsize=12)
ax.set_title("Churn Rate by Technical Support Status", fontsize=14, pad=TITLE_PAD)
save_fig("08_churn_by_tech_support.png")

# ─────────────────────────────────────────────────────────────
# CHART 09 — Churn by Online Security
# ─────────────────────────────────────────────────────────────
print("Chart 09 — Churn by Online Security")
os_rate = df.groupby("OnlineSecurity")["Churn_Binary"].mean().reset_index()
os_rate.columns = ["OnlineSecurity", "Churn_Rate"]
os_rate["Churn_Rate"] *= 100

fig, ax = plt.subplots(figsize=(7, 5))
colors2 = ["#e05c5c", "#5b9bd5", "#aaaaaa"][:len(os_rate)]
bars2 = ax.bar(os_rate["OnlineSecurity"], os_rate["Churn_Rate"],
               color=colors2, edgecolor="white", width=0.5)
for bar, rate in zip(bars2, os_rate["Churn_Rate"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f"{rate:.1f}%", ha="center", va="bottom", fontsize=12, fontweight="bold")
ax.set_ylim(0, 55)
ax.set_xlabel("Online Security Subscription", fontsize=12)
ax.set_ylabel("Churn Rate (%)", fontsize=12)
ax.set_title("Churn Rate by Online Security Status", fontsize=14, pad=TITLE_PAD)
save_fig("09_churn_by_online_security.png")

# ─────────────────────────────────────────────────────────────
# CHART 10 — Correlation Heatmap
# ─────────────────────────────────────────────────────────────
print("Chart 10 — Correlation Heatmap")
numeric_cols = ["tenure", "MonthlyCharges", "TotalCharges", "Churn_Binary", "SeniorCitizen"]
corr = df[numeric_cols].corr(method="pearson")
fig, ax = plt.subplots(figsize=(7, 6))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
            linewidths=0.5, linecolor="white",
            cbar_kws={"shrink": 0.8}, ax=ax)
ax.set_title("Pearson Correlation Matrix\n(Numeric Variables)", fontsize=14, pad=TITLE_PAD)
save_fig("10_correlation_heatmap.png")

# ─────────────────────────────────────────────────────────────
# CHART 11 — Monthly Charges Comparison (KDE)
# ─────────────────────────────────────────────────────────────
print("Chart 11 — Monthly Charges KDE Comparison")
fig, ax = plt.subplots(figsize=(8, 5))
sns.kdeplot(df[df["Churn"] == "No"]["MonthlyCharges"],  label="Retained", color="#5b9bd5", fill=True, alpha=0.4, ax=ax)
sns.kdeplot(df[df["Churn"] == "Yes"]["MonthlyCharges"], label="Churned",  color="#e05c5c", fill=True, alpha=0.4, ax=ax)
ax.set_title("Monthly Charges Distribution: Churned vs Retained Customers", fontsize=13, pad=TITLE_PAD)
ax.set_xlabel("Monthly Charges (USD)", fontsize=12)
ax.set_ylabel("Density", fontsize=12)
ax.legend(fontsize=12)
save_fig("11_monthly_charges_kde.png")

# ─────────────────────────────────────────────────────────────
# CHART 12 — Tenure Distribution Comparison (Violin)
# ─────────────────────────────────────────────────────────────
print("Chart 12 — Tenure Distribution Comparison (Violin)")
fig, ax = plt.subplots(figsize=(7, 5))
sns.violinplot(data=df, x="Churn", y="tenure",
               palette=CHURN_PALETTE, inner="quartile", linewidth=1.2, ax=ax)
ax.set_title("Tenure Distribution by Churn Status", fontsize=14, pad=TITLE_PAD)
ax.set_xlabel("Churn Status", fontsize=12)
ax.set_ylabel("Tenure (Months)", fontsize=12)
ax.set_xticklabels(["Retained (No)", "Churned (Yes)"])
save_fig("12_tenure_distribution_violin.png")

# ─────────────────────────────────────────────────────────────
# CHART 13 — Potential Contributing Factors Analysis
# ─────────────────────────────────────────────────────────────
print("Chart 13 — Contributing Factors Analysis")
churned_df = df[df["Churn"] == "Yes"].copy()
reason_counts = churned_df["Churn_Reason"].value_counts().sort_values(ascending=True)

fig, ax = plt.subplots(figsize=(10, 6))
colors_reasons = ["#e05c5c" if i == len(reason_counts) - 1 else "#5b9bd5"
                  for i in range(len(reason_counts))]
bars_r = ax.barh(reason_counts.index, reason_counts.values,
                 color=colors_reasons, edgecolor="white")
for bar, val in zip(bars_r, reason_counts.values):
    ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height() / 2,
            f"{val:,}", va="center", fontsize=10)
ax.set_xlabel("Number of Churned Customers", fontsize=12)
ax.set_title("Potential Churn Reason Categories\n(Churned Customers Only — Highest-Priority Factor per Customer)",
             fontsize=12, pad=TITLE_PAD)
ax.set_xlim(0, reason_counts.max() * 1.15)
fig.text(0.5, -0.02,
         "Note: These are potential contributing factors based on observable data patterns. "
         "They are not confirmed cancellation reasons.",
         ha="center", fontsize=9, style="italic", color="grey")
save_fig("13_contributing_factors.png")

print("\nAll 13 visualizations saved to: visualizations/")
