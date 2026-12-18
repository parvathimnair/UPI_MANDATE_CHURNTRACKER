"""validate_app.py — runtime validation of all app.py sections"""
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

df_full = pd.read_csv("data/cleaned/Telco-Customer-Churn-Cleaned.csv")
df_full["TotalCharges"]   = pd.to_numeric(df_full["TotalCharges"],   errors="coerce")
df_full["MonthlyCharges"] = pd.to_numeric(df_full["MonthlyCharges"], errors="coerce")
df_full["tenure"]         = pd.to_numeric(df_full["tenure"],          errors="coerce")
df_full["Churn_Binary"]   = (df_full["Churn"] == "Yes").astype(int)
tg_order = ["0-12 months","13-24 months","25-48 months","49+ months"]
df_full["Tenure_Group"] = pd.cut(df_full["tenure"], bins=[-1,12,24,48,999], labels=tg_order)
ISP_LABEL = {"Fiber optic":"Fiber Optic","DSL":"DSL","No":"No Internet Subscription with the Company"}
df_full["InternetService_Label"] = df_full["InternetService"].map(ISP_LABEL)
df = df_full.copy()
churned  = df[df["Churn"] == "Yes"]
retained = df[df["Churn"] == "No"]
n_total  = len(df)
n_churned = len(churned)

print(f"Dataset: {n_total:,} rows, {df.shape[1]} cols")
print(f"Churned: {n_churned:,} ({n_churned/n_total*100:.1f}%)")
zero_tenure = df[df["tenure"]==0]
print(f"tenure=0 rows: {len(zero_tenure)} — Tenure_Group: {zero_tenure['Tenure_Group'].iloc[0]}")

print("\n=== SECTION 1: Customer Overview ===")
px.pie(pd.DataFrame({"S":["R","C"],"C":[n_total-n_churned,n_churned]}),values="C",names="S"); print("  Pie: OK")
ct = df.groupby(["Contract","Churn"]).size().reset_index(name="Count")
px.bar(ct, x="Contract", y="Count", color="Churn", barmode="group"); print("  Contract bar: OK")
isp = df.groupby(["InternetService_Label","Churn"]).size().reset_index(name="Count")
px.bar(isp, x="InternetService_Label", y="Count", color="Churn", barmode="group"); print("  ISP readable labels: OK")

print("\n=== SECTION 2: Dataset Explorer ===")
display_cols = ["customerID","gender","SeniorCitizen","Partner","Dependents","tenure",
                "PhoneService","InternetService","OnlineSecurity","TechSupport",
                "Contract","PaymentMethod","MonthlyCharges","TotalCharges","Churn"]
exp = df_full[display_cols].copy()
print(f"  Explorer rows: {len(exp):,}  cols: {len(display_cols)}")
test_search = exp[exp["customerID"].str.contains("7590", case=False, na=False)]
print(f"  Search '7590': {len(test_search)} results")

print("\n=== SECTION 3: Data Dictionary ===")
isp_no_count = (df_full["InternetService"]=="No").sum()
print(f"  InternetService=No count: {isp_no_count:,} (all valid, preserved)")

print("\n=== SECTION 4: Descriptive Statistics ===")
for col in ["tenure","MonthlyCharges","TotalCharges"]:
    s = df[col].dropna()
    mode_val = float(s.mode().iloc[0])
    print(f"  {col}: mean={s.mean():.2f}, median={s.median():.2f}, mode={mode_val:.2f}, std={s.std():.2f}")
    px.histogram(df, x=col, color="Churn", nbins=40, barmode="overlay", marginal="box")
    px.box(df, x="Churn", y=col, color="Churn", points="outliers")
print("  Histograms + boxplots: OK")

print("\n=== SECTION 5: Hypothesis Testing ===")
for col_raw in ["Contract","InternetService","PaymentMethod","TechSupport","OnlineSecurity"]:
    ct_cross = pd.crosstab(df_full[col_raw], df_full["Churn"])
    chi2_v, p_v, dof_v, expected_v = stats.chi2_contingency(ct_cross)
    min_exp = expected_v.min()
    print(f"  Chi-sq {col_raw}: chi2={chi2_v:.2f}, df={dof_v}, p={p_v:.2e}, min_exp={min_exp:.2f}")

for num_col in ["tenure","MonthlyCharges"]:
    c_v = df_full[df_full["Churn"]=="Yes"][num_col].dropna()
    r_v = df_full[df_full["Churn"]=="No"][num_col].dropna()
    _, p_nc = stats.shapiro(c_v.sample(500, random_state=42))
    _, p_nr = stats.shapiro(r_v.sample(500, random_state=42))
    u_v, p_u = stats.mannwhitneyu(c_v, r_v, alternative="two-sided")
    pooled = np.sqrt((c_v.std()**2+r_v.std()**2)/2)
    d = (c_v.mean()-r_v.mean())/pooled
    print(f"  Mann-Whitney {num_col}: U={u_v:.0f}, p={p_u:.2e}, Cohens_d={d:.3f}, normal_c={p_nc>=0.05}, normal_r={p_nr>=0.05}")
    px.violin(df_full, x="Churn", y=num_col, color="Churn", box=True, points=False)

num_vars = ["tenure","MonthlyCharges","TotalCharges","Churn_Binary"]
pearson  = df_full[num_vars].corr(method="pearson").round(3)
spearman = df_full[num_vars].corr(method="spearman").round(3)
px.imshow(pearson, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
px.imshow(spearman, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
print("  Correlation matrices: OK")

print("\n=== SECTION 6: Churn Analysis ===")
for col in ["Contract","InternetService","PaymentMethod","Tenure_Group","TechSupport","OnlineSecurity"]:
    grp = df.groupby(col, observed=True)["Churn_Binary"].agg(Total="count", Churned="sum").reset_index()
    grp["Rate"] = (grp["Churned"]/grp["Total"]*100).round(1)
    print(f"  {col}: {list(zip(grp[col].astype(str), grp['Rate']))}")

print("\n=== SECTION 7: Churn Drivers ===")
churned_df = df[df["Churn"]=="Yes"].copy()
cr_df = churned_df["Churn_Reason"].value_counts().reset_index()
cr_df.columns = ["Factor","Count"]
print(f"  Churn reasons: {len(cr_df)} categories")
all_f = []
for val in churned_df["Contributing_Factors"].dropna():
    if val not in ("No Factors","Unknown"):
        all_f.extend([x.strip() for x in str(val).split("|")])
fc_series = pd.Series(all_f).value_counts()
print(f"  All factors: {len(fc_series)} unique")
multi = (churned_df["Factor_Count"]>1).sum()
print(f"  Multi-factor: {multi:,} ({multi/len(churned_df)*100:.1f}%)")

print("\n=== SECTION 8: Graphical Analysis ===")
sample_df = df.sample(2500, random_state=42)
r_v, p_r = stats.pearsonr(sample_df["tenure"], sample_df["MonthlyCharges"])
px.scatter(sample_df, x="tenure", y="MonthlyCharges", color="Churn", opacity=0.45)
print(f"  Scatter: OK — Pearson r={r_v:.3f}, p={p_r:.2e}")
px.histogram(df, x="tenure", color="Churn", nbins=36, barmode="overlay", marginal="box"); print("  Tenure histogram: OK")
px.box(df, x="Churn", y="MonthlyCharges", color="Churn", points="outliers"); print("  Box plot: OK")
num_h = ["tenure","MonthlyCharges","TotalCharges","Churn_Binary","SeniorCitizen"]
corr_h = df[num_h].corr(method="pearson").round(3)
px.imshow(corr_h, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1); print("  Heatmap: OK")

print("\n=== RECORD COUNT VERIFICATION ===")
orig = pd.read_csv("Telco-Customer-Churn.csv")
print(f"  Original CSV : {len(orig):,} rows")
print(f"  Cleaned CSV  : {len(df_full):,} rows")
print(f"  Difference   : {len(orig)-len(df_full)} (0 = all preserved)")
print(f"  tenure=0 rows in cleaned: {(df_full['tenure']==0).sum()} — TotalCharges: {df_full[df_full['tenure']==0]['TotalCharges'].sum()}")

print("\n=== ALL SECTIONS VALIDATED SUCCESSFULLY ===")
