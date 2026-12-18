"""
app.py  —  Customer Churn Analytics Dashboard
MCA Academic Project | IBM Telco Customer Churn Dataset
Run:  streamlit run app.py
"""

import os, warnings
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

warnings.filterwarnings("ignore")

# ── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="Customer Churn Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── COLOUR CONSTANTS ─────────────────────────────────────────
C_CHURN  = "#D94F4F"
C_RETAIN = "#3A7DC9"
C_GOLD   = "#E8962E"
C_GREY   = "#8E9AAB"
C_GREEN  = "#3DAA6E"
C_PURPLE = "#7B5EA7"
C_TEAL   = "#2A9D8F"
C_AMBER  = "#E9C46A"

ISP_LABEL = {          # clean display names for InternetService
    "Fiber optic": "Fiber Optic",
    "DSL":         "DSL",
    "No":          "No Internet Subscription with the Company",
}

# ── DATA LOADING ─────────────────────────────────────────────
@st.cache_data
def load_data():
    root = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(root, "data", "cleaned", "Telco-Customer-Churn-Cleaned.csv")
    df = pd.read_csv(path)
    df["TotalCharges"]   = pd.to_numeric(df["TotalCharges"],   errors="coerce")
    df["MonthlyCharges"] = pd.to_numeric(df["MonthlyCharges"], errors="coerce")
    df["tenure"]         = pd.to_numeric(df["tenure"],          errors="coerce")
    df["Churn_Binary"]   = (df["Churn"] == "Yes").astype(int)
    # Fix Tenure_Group — tenure=0 customers get "0-12 months"
    tg_order = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]
    df["Tenure_Group"] = pd.cut(
        df["tenure"],
        bins=[-1, 12, 24, 48, 999],
        labels=tg_order,
    )
    # Readable ISP label
    df["InternetService_Label"] = df["InternetService"].map(ISP_LABEL)
    return df

df_full = load_data()

# ── SIDEBAR FILTERS (filters only — navigation moved to top) ──
with st.sidebar:
    st.markdown("### 🔍 Filters")
    st.caption("Applies to all analysis sections.")

    sel_contracts = st.multiselect(
        "Contract Type",
        sorted(df_full["Contract"].unique()),
        default=sorted(df_full["Contract"].unique()),
    )
    sel_isp = st.multiselect(
        "Internet Service",
        sorted(df_full["InternetService"].unique()),
        default=sorted(df_full["InternetService"].unique()),
        format_func=lambda x: ISP_LABEL.get(x, x),
    )
    sel_churn = st.multiselect(
        "Churn Status", ["Yes", "No"], default=["Yes", "No"]
    )
    st.caption("⚠️ Churn factors are potential statistical associations — not confirmed cancellation reasons.")

# ── APPLY FILTERS ─────────────────────────────────────────────
df = df_full[
    df_full["Contract"].isin(sel_contracts) &
    df_full["InternetService"].isin(sel_isp) &
    df_full["Churn"].isin(sel_churn)
].copy()

churned  = df[df["Churn"] == "Yes"]
retained = df[df["Churn"] == "No"]
n_total    = len(df)
n_churned  = len(churned)
n_retained = len(retained)
churn_pct  = n_churned / n_total * 100 if n_total > 0 else 0

# ── HELPER ───────────────────────────────────────────────────
def caption(text: str):
    st.markdown(f"<p style='color:#57606a;font-size:0.88rem;margin-top:-8px'>{text}</p>",
                unsafe_allow_html=True)

def section_note(text: str):
    st.info(text)

# ── TOP NAVIGATION + GLOBAL STYLES ───────────────────────────
st.markdown("""
<style>
/* ── Page background ── */
.stApp {background: #f4f6fb;}
section[data-testid="stSidebar"] {background: #1e2a3a;}
section[data-testid="stSidebar"] * {color: #d8e3f0 !important;}
section[data-testid="stSidebar"] .stCaption {color: #9eb3cc !important;}

/* ── Main content area ── */
.block-container {
    background: #ffffff;
    border-radius: 14px;
    padding: 2rem 2.5rem 3rem 2.5rem;
    box-shadow: 0 2px 12px rgba(30,42,58,0.07);
    max-width: 1280px;
}

/* ── Navigation pills ── */
div[data-testid="stHorizontalBlock"] > div {flex: 1 1 0;}
div[data-baseweb="radio"] > div {gap: 4px; flex-wrap: wrap;}
div[data-baseweb="radio"] label {
    background: #eef1f8;
    border-radius: 20px;
    padding: 6px 14px;
    font-size: 0.80rem;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
    border: 1px solid #d5daea;
    transition: background 0.15s, color 0.15s;
    color: #2c3a52;
}
div[data-baseweb="radio"] label:hover {background: #d6dff5; color: #1a2540;}
div[data-baseweb="radio"] input:checked + div {
    background: #3A7DC9;
    color: white !important;
    border-color: #3A7DC9;
}

/* ── Metric cards ── */
div[data-testid="metric-container"] {
    background: #f0f4fc;
    border: 1px solid #d5dff0;
    border-radius: 10px;
    padding: 12px 16px;
}
div[data-testid="metric-container"] label {color: #4a5568; font-size: 0.82rem;}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #1a2f52; font-weight: 700;
}

/* ── Section headers ── */
h1 {color: #1a2f52; font-size: 1.6rem !important; font-weight: 700 !important;}
h2 {color: #1e3a5f; font-size: 1.25rem !important; font-weight: 600 !important;}
h3 {color: #2a4a72; font-size: 1.05rem !important; font-weight: 600 !important;}

/* ── Dataframe ── */
div[data-testid="stDataFrame"] {border-radius: 8px; overflow: hidden;}
</style>
""", unsafe_allow_html=True)

st.markdown("## 📊 Customer Churn Analytics")
st.caption("IBM Telco Customer Churn Dataset · 7,043 records · MCA Academic Project")

SECTIONS = [
    "🏠 Overview",
    "🗂️ Dataset",
    "📐 Descriptive Stats",
    "🧪 Hypothesis Testing",
    "📉 Churn Analysis",
    "🔎 Churn Drivers",
    "📊 Graphical Analysis",
]

page = st.radio(
    "Navigate",
    SECTIONS,
    horizontal=True,
    label_visibility="collapsed",
)
st.divider()


# ════════════════════════════════════════════════════════════════
# SECTION 1 — CUSTOMER OVERVIEW
# ════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.title("🏠 Customer Overview")
    st.divider()

    # ── KPI CARDS ────────────────────────────────────────────
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Customers",    f"{n_total:,}",
              help="Total number of customer records in the selected filter view.")
    c2.metric("Churned Customers",  f"{n_churned:,}",
              help="Number of customers who left the company (Churn = Yes).")
    c3.metric("Retained Customers", f"{n_retained:,}",
              help="Number of customers who stayed with the company (Churn = No).")
    c4.metric("Churn Rate",         f"{churn_pct:.1f}%",
              help="Percentage of customers who churned out of the total.")
    c5.metric("Avg Monthly Charges",f"${df['MonthlyCharges'].mean():.2f}",
              help="Average amount billed per month per customer (USD).")
    c6.metric("Avg Tenure",         f"{df['tenure'].mean():.1f} months",
              help="Average months customers have stayed with the company.")
    st.divider()

    # ── CHURN DISTRIBUTION PIE ────────────────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        pie_df = pd.DataFrame({
            "Status": ["Retained (No)", "Churned (Yes)"],
            "Count":  [n_retained, n_churned],
        })
        fig_pie = px.pie(
            pie_df, values="Count", names="Status",
            color="Status",
            color_discrete_map={"Churned (Yes)": C_CHURN, "Retained (No)": C_RETAIN},
            title="Overall Churn Distribution",
            hole=0.42,
        )
        fig_pie.update_traces(textposition="outside", textinfo="percent+label")
        fig_pie.update_layout(margin=dict(t=55, b=15))
        st.plotly_chart(fig_pie, width="stretch")
        caption(
            f"Out of {n_total:,} customers, {n_churned:,} ({churn_pct:.1f}%) churned and "
            f"{n_retained:,} ({100-churn_pct:.1f}%) were retained. "
            "This donut chart shows the proportion of customers who left vs those who stayed."
        )

    # ── CONTRACT BREAKDOWN BAR ────────────────────────────────
    with col_b:
        ct_df = df.groupby(["Contract", "Churn"]).size().reset_index(name="Count")
        fig_ct = px.bar(
            ct_df, x="Contract", y="Count", color="Churn",
            color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
            barmode="group",
            title="Customer Count by Contract Type",
            labels={"Count": "Number of Customers", "Churn": "Churn Status"},
        )
        fig_ct.update_layout(xaxis_title="Contract Type", yaxis_title="Number of Customers")
        st.plotly_chart(fig_ct, width="stretch")
        caption(
            "Customers are grouped by their contract type. "
            "Month-to-month contracts have the most customers overall and also the highest number of churned customers. "
            "Two-year contract customers rarely churn."
        )

    # ── DEMOGRAPHICS ─────────────────────────────────────────
    col_c, col_d = st.columns(2)
    with col_c:
        gen_df = df.groupby(["gender", "Churn"]).size().reset_index(name="Count")
        fig_gen = px.bar(
            gen_df, x="gender", y="Count", color="Churn",
            color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
            barmode="group",
            title="Customer Count by Gender",
            labels={"Count": "Number of Customers", "gender": "Gender"},
        )
        fig_gen.update_layout(xaxis_title="Gender", yaxis_title="Number of Customers")
        st.plotly_chart(fig_gen, width="stretch")
        caption(
            "Gender distribution is roughly equal. "
            "Churn rates are similar for male and female customers, "
            "suggesting gender alone is not a strong differentiating factor."
        )

    with col_d:
        sen_df = df.groupby(["SeniorCitizen_Label", "Churn"]).size().reset_index(name="Count")
        fig_sen = px.bar(
            sen_df, x="SeniorCitizen_Label", y="Count", color="Churn",
            color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
            barmode="group",
            title="Customer Count by Senior Citizen Status",
            labels={"SeniorCitizen_Label": "Senior Citizen", "Count": "Number of Customers"},
        )
        fig_sen.update_layout(xaxis_title="Senior Citizen (Yes / No)", yaxis_title="Number of Customers")
        st.plotly_chart(fig_sen, width="stretch")
        caption(
            "Non-senior customers make up the majority of the dataset. "
            "Senior citizens (1 = Yes) show a comparatively higher churn rate, "
            "which may warrant targeted retention efforts."
        )

    # ── INTERNET SERVICE ─────────────────────────────────────
    isp_df = df.groupby(["InternetService_Label", "Churn"]).size().reset_index(name="Count")
    fig_isp_ov = px.bar(
        isp_df, x="InternetService_Label", y="Count", color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        barmode="group",
        title="Customer Count by Internet Service Type",
        labels={"InternetService_Label": "Internet Service", "Count": "Number of Customers"},
    )
    fig_isp_ov.update_layout(xaxis_title="Internet Service", yaxis_title="Number of Customers")
    st.plotly_chart(fig_isp_ov, width="stretch")
    caption(
        "'No Internet Subscription with the Company' means the customer does not purchase an internet "
        "package from this telecom provider — it does NOT mean they have no internet access elsewhere. "
        "Fiber optic customers show the highest absolute and relative churn numbers."
    )


# ════════════════════════════════════════════════════════════════
# SECTION 2 — DATASET EXPLORER
# ════════════════════════════════════════════════════════════════
elif page == "🗂️ Dataset":
    st.title("🗂️ Dataset Explorer")
    r1, r2, r3 = st.columns(3)
    r1.metric("Total Records", "7,043")
    r2.metric("Original Columns", "21")
    r3.metric("Cleaned Columns", "28")
    st.divider()

    # ── DISPLAY COLUMNS ──────────────────────────────────────
    display_cols = [
        "customerID", "gender", "SeniorCitizen", "Partner", "Dependents",
        "tenure", "PhoneService", "InternetService", "OnlineSecurity",
        "TechSupport", "Contract", "PaymentMethod",
        "MonthlyCharges", "TotalCharges", "Churn",
    ]

    # ── SEARCH AND FILTERS ───────────────────────────────────
    st.subheader("Search and Filter")
    fa, fb, fc, fd = st.columns(4)
    search_id  = fa.text_input("Search by Customer ID", placeholder="e.g. 7590-VHVEG")
    f_contract = fb.multiselect("Contract", sorted(df_full["Contract"].unique()),
                                default=sorted(df_full["Contract"].unique()))
    f_isp      = fc.multiselect("Internet Service",
                                sorted(df_full["InternetService"].unique()),
                                default=sorted(df_full["InternetService"].unique()),
                                format_func=lambda x: ISP_LABEL.get(x, x))
    f_churn    = fd.multiselect("Churn", ["Yes", "No"], default=["Yes", "No"])

    explorer_df = df_full[display_cols].copy()
    if search_id:
        explorer_df = explorer_df[explorer_df["customerID"].str.contains(search_id, case=False, na=False)]
    explorer_df = explorer_df[
        explorer_df["Contract"].isin(f_contract) &
        explorer_df["InternetService"].isin(f_isp) &
        explorer_df["Churn"].isin(f_churn)
    ]

    st.markdown(f"**Showing {len(explorer_df):,} records** (of 7,043 total)")
    st.dataframe(
        explorer_df.reset_index(drop=True),
        width="stretch",
        height=480,
    )
    caption(
        "Scroll horizontally to see all columns. Use the search box to find a specific Customer ID. "
        "All values shown are from the actual dataset — no information has been fabricated."
    )



# ════════════════════════════════════════════════════════════════
# SECTION 4 — DESCRIPTIVE STATISTICS
# ════════════════════════════════════════════════════════════════
elif page == "📐 Descriptive Stats":
    st.title("📐 Descriptive Statistical Analysis")
    st.divider()

    num_cols_desc = ["tenure", "MonthlyCharges", "TotalCharges"]
    units = {"tenure": "months", "MonthlyCharges": "USD ($)", "TotalCharges": "USD ($)"}

    for col in num_cols_desc:
        st.subheader(f"{col} ({units[col]})")
        series = df[col].dropna()
        try:
            mode_val = float(series.mode().iloc[0])
        except Exception:
            mode_val = float("nan")

        mean_v   = series.mean()
        median_v = series.median()
        std_v    = series.std()

        summary = pd.DataFrame({
            "Statistic": ["Mean", "Median", "Mode", "Variance", "Std Dev",
                          "Min", "Max", "Q1 (25th pct)", "Q2 / Median (50th pct)", "Q3 (75th pct)"],
            f"Value ({units[col]})": [
                round(mean_v, 2), round(median_v, 2), round(mode_val, 2),
                round(series.var(), 2), round(std_v, 2),
                round(series.min(), 2), round(series.max(), 2),
                round(series.quantile(0.25), 2),
                round(series.quantile(0.50), 2),
                round(series.quantile(0.75), 2),
            ]
        })
        st.dataframe(summary, width="content", hide_index=True)

        fig_hist = px.histogram(
            df, x=col, color="Churn",
            color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
            nbins=40, barmode="overlay", opacity=0.72,
            title=f"Distribution of {col} ({units[col]})",
            labels={col: f"{col} ({units[col]})", "count": "Number of Customers"},
        )
        fig_hist.update_layout(xaxis_title=f"{col} ({units[col]})", yaxis_title="Number of Customers")
        st.plotly_chart(fig_hist, width="stretch")
        caption(
            f"Distribution of {col} for all customers. "
            f"Red = churned, Blue = retained. "
            f"Mean = {mean_v:.2f} {units[col]}, Median = {median_v:.2f} {units[col]}."
        )
        st.divider()

# ════════════════════════════════════════════════════════════════
# SECTION — HYPOTHESIS TESTING
# ════════════════════════════════════════════════════════════════
elif page == "🧪 Hypothesis Testing":
    st.title("🧪 Hypothesis Testing Analysis")
    st.divider()

    alpha = 0.05

    # ── Helper: p-value badge HTML ────────────────────────────
    def pval_badge(p):
        lbl = "p < 0.0001" if p < 0.0001 else f"p = {p:.4f}"
        if p < alpha:
            return (f"<span style='background:#D94F4F;color:white;padding:4px 10px;"
                    f"border-radius:12px;font-size:0.85rem;font-weight:600'>"
                    f"✓ Significant &nbsp;|&nbsp; {lbl}</span>")
        else:
            return (f"<span style='background:#8E9AAB;color:white;padding:4px 10px;"
                    f"border-radius:12px;font-size:0.85rem;font-weight:600'>"
                    f"✗ Not Significant &nbsp;|&nbsp; {lbl}</span>")

    # ── Pre-compute all tests on the full dataset ─────────────
    ct1 = pd.crosstab(df_full["Contract"],       df_full["Churn"])
    chi2_contract, p_contract, dof1, _ = stats.chi2_contingency(ct1)

    ct2 = pd.crosstab(df_full["InternetService"], df_full["Churn"])
    chi2_isp, p_isp, dof2, _           = stats.chi2_contingency(ct2)

    ct3 = pd.crosstab(df_full["PaymentMethod"],  df_full["Churn"])
    chi2_pay, p_pay, dof3, _            = stats.chi2_contingency(ct3)

    ct4 = pd.crosstab(df_full["TechSupport"],    df_full["Churn"])
    chi2_tech, p_tech, dof4, _          = stats.chi2_contingency(ct4)

    ct5 = pd.crosstab(df_full["OnlineSecurity"], df_full["Churn"])
    chi2_sec, p_sec, dof5, _            = stats.chi2_contingency(ct5)

    c_ten = df_full[df_full["Churn"] == "Yes"]["tenure"].dropna()
    r_ten = df_full[df_full["Churn"] == "No"]["tenure"].dropna()
    u_ten, p_tenure = stats.mannwhitneyu(c_ten, r_ten, alternative="two-sided")

    c_mc = df_full[df_full["Churn"] == "Yes"]["MonthlyCharges"].dropna()
    r_mc = df_full[df_full["Churn"] == "No"]["MonthlyCharges"].dropna()
    u_mc, p_mc = stats.mannwhitneyu(c_mc, r_mc, alternative="two-sided")

    p_ten_lbl = "p < 0.0001" if p_tenure < 0.0001 else f"p = {p_tenure:.4f}"
    p_mc_lbl  = "p < 0.0001" if p_mc     < 0.0001 else f"p = {p_mc:.4f}"

    # ════════════════════════════════════════════════════════
    # PART A — CATEGORICAL TESTS (Chi-Square)
    # ════════════════════════════════════════════════════════
    st.markdown("## Part A — Categorical Data Tests (Chi-Square)")
    st.divider()

    chi_configs = [
        ("Contract",       "Contract Type",    p_contract, chi2_contract, dof1),
        ("InternetService","Internet Service", p_isp,      chi2_isp,      dof2),
        ("PaymentMethod",  "Payment Method",   p_pay,      chi2_pay,      dof3),
        ("TechSupport",    "Tech Support",     p_tech,     chi2_tech,     dof4),
        ("OnlineSecurity", "Online Security",  p_sec,      chi2_sec,      dof5),
    ]

    for col_raw, col_name, p_val, chi2_val, dof_val in chi_configs:
        # Churn rate per category
        grp = df_full.groupby(col_raw)["Churn_Binary"].agg(
            Total="count", Churned="sum"
        ).reset_index()
        grp["Churn_Rate"] = (grp["Churned"] / grp["Total"] * 100).round(1)
        grp["Retained_Rate"] = 100 - grp["Churn_Rate"]
        grp = grp.rename(columns={col_raw: "Category"})
        grp["p_lbl"] = "p < 0.0001" if p_val < 0.0001 else f"p = {p_val:.4f}"

        # Header row: title + badge
        h_col, b_col = st.columns([3, 2])
        with h_col:
            st.subheader(f"Test: {col_name} vs Churn")
            st.markdown(
                f"<small style='color:#57606a'>Chi-Square · χ² = {chi2_val:.1f} · "
                f"Degrees of freedom = {dof_val}</small>",
                unsafe_allow_html=True,
            )
        with b_col:
            st.markdown(
                f"<div style='margin-top:14px'>{pval_badge(p_val)}</div>",
                unsafe_allow_html=True,
            )

        # Grouped bar: Churned % and Retained % side by side per category
        bar_df = grp.melt(
            id_vars="Category",
            value_vars=["Churn_Rate", "Retained_Rate"],
            var_name="Status", value_name="Percentage"
        )
        bar_df["Status"] = bar_df["Status"].map(
            {"Churn_Rate": "Churned (%)", "Retained_Rate": "Retained (%)"}
        )
        bar_df["Label"] = bar_df["Percentage"].map(lambda x: f"{x:.1f}%")

        fig_cat = px.bar(
            bar_df,
            x="Category", y="Percentage",
            color="Status",
            color_discrete_map={"Churned (%)": C_CHURN, "Retained (%)": C_RETAIN},
            barmode="group",
            text="Label",
            title=f"Churn vs Retained Rate (%) by {col_name}",
            labels={"Percentage": "Percentage of Customers (%)", "Category": col_name},
            height=360,
        )
        fig_cat.update_traces(textposition="outside", textfont_size=11)
        fig_cat.update_layout(
            legend_title="Customer Group",
            xaxis_title=col_name,
            yaxis_title="Percentage of Customers (%)",
            yaxis=dict(range=[0, 115], gridcolor="#edf0f5"),
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(t=50, b=40),
        )
        st.plotly_chart(fig_cat, width="stretch")
        # Short interpretation line
        max_cat = grp.loc[grp["Churn_Rate"].idxmax(), "Category"]
        min_cat = grp.loc[grp["Churn_Rate"].idxmin(), "Category"]
        caption(
            f"'{max_cat}' has the highest churn rate ({grp['Churn_Rate'].max():.1f}%) "
            f"while '{min_cat}' has the lowest ({grp['Churn_Rate'].min():.1f}%). "
            f"Chi-Square test: χ² = {chi2_val:.1f}, df = {dof_val}, "
            f"{'p < 0.0001' if p_val < 0.0001 else f'p = {p_val:.4f}'}. "
            f"{'The difference IS statistically significant.' if p_val < alpha else 'The difference is NOT statistically significant.'}"
        )
        st.divider()

    # ════════════════════════════════════════════════════════
    # PART B — NUMERICAL TESTS (Mann-Whitney U)
    # ════════════════════════════════════════════════════════
    st.markdown("## Part B — Numerical Data Tests (Mann-Whitney U)")
    st.divider()

    num_configs = [
        ("tenure",         "Tenure",          "months", c_ten, r_ten, p_tenure, u_ten),
        ("MonthlyCharges", "Monthly Charges", "USD",    c_mc,  r_mc,  p_mc,     u_mc),
    ]

    for col_raw, col_name, unit, c_vals, r_vals, p_val, u_stat in num_configs:
        h_col, b_col = st.columns([3, 2])
        with h_col:
            st.subheader(f"Test: {col_name} — Churned vs Retained")
            st.markdown(
                f"<small style='color:#57606a'>Mann-Whitney U · U = {u_stat:,.0f} · "
                f"Churned n = {len(c_vals):,} · Retained n = {len(r_vals):,}</small>",
                unsafe_allow_html=True,
            )
        with b_col:
            st.markdown(
                f"<div style='margin-top:14px'>{pval_badge(p_val)}</div>",
                unsafe_allow_html=True,
            )

        # Side-by-side KPI metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric(f"Churned — Mean {col_name}",   f"{c_vals.mean():.1f} {unit}")
        m2.metric(f"Retained — Mean {col_name}",  f"{r_vals.mean():.1f} {unit}")
        m3.metric(f"Churned — Median {col_name}",  f"{c_vals.median():.1f} {unit}")
        m4.metric(f"Retained — Median {col_name}", f"{r_vals.median():.1f} {unit}")

        # Overlapping histogram with mean lines
        fig_num = go.Figure()
        fig_num.add_trace(go.Histogram(
            x=r_vals, name="Retained",
            marker_color=C_RETAIN, opacity=0.65,
            nbinsx=36, histnorm="percent",
        ))
        fig_num.add_trace(go.Histogram(
            x=c_vals, name="Churned",
            marker_color=C_CHURN, opacity=0.65,
            nbinsx=36, histnorm="percent",
        ))
        # Mean lines
        fig_num.add_vline(
            x=c_vals.mean(), line=dict(color=C_CHURN, dash="dash", width=2),
            annotation_text=f"Churned mean: {c_vals.mean():.1f}",
            annotation_position="top right",
            annotation_font=dict(color=C_CHURN, size=11),
        )
        fig_num.add_vline(
            x=r_vals.mean(), line=dict(color=C_RETAIN, dash="dash", width=2),
            annotation_text=f"Retained mean: {r_vals.mean():.1f}",
            annotation_position="top left",
            annotation_font=dict(color=C_RETAIN, size=11),
        )
        p_disp = "p < 0.0001" if p_val < 0.0001 else f"p = {p_val:.4f}"
        fig_num.update_layout(
            barmode="overlay",
            title=f"{col_name} Distribution: Churned vs Retained  |  Mann-Whitney U  |  {p_disp}",
            xaxis_title=f"{col_name} ({unit})",
            yaxis_title="Percentage of Customers (%)",
            legend_title="Churn Status",
            plot_bgcolor="white",
            paper_bgcolor="white",
            yaxis=dict(gridcolor="#edf0f5"),
            height=380,
        )
        st.plotly_chart(fig_num, width="stretch")

        diff = abs(c_vals.mean() - r_vals.mean())
        direction = "lower" if c_vals.mean() < r_vals.mean() else "higher"
        caption(
            f"Churned customers have a {direction} mean {col_name} "
            f"({c_vals.mean():.1f} {unit}) compared to retained customers ({r_vals.mean():.1f} {unit}) — "
            f"a difference of {diff:.1f} {unit}. "
            f"The Mann-Whitney U test confirms this difference is statistically significant "
            f"(U = {u_stat:,.0f}, {p_disp}). "
            "The dashed vertical lines mark the mean for each group."
        )
        st.divider()



# ════════════════════════════════════════════════════════════════
# SECTION 6 — CHURN ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "📉 Churn Analysis":
    st.title("📉 Customer Churn Analysis")
    st.divider()

    # KPIs
    k1, k2, k3 = st.columns(3)
    k1.metric("Total Customers (filtered)", f"{n_total:,}")
    k2.metric("Churned", f"{n_churned:,}  ({churn_pct:.1f}%)")
    k3.metric("Retained", f"{n_retained:,}  ({100-churn_pct:.1f}%)")
    st.divider()

    def churn_rate_bar(group_col, label, isp_map=False):
        grp = df.groupby(group_col)["Churn_Binary"].agg(
            Total="count", Churned="sum"
        ).reset_index()
        grp["Churn_Rate_%"] = (grp["Churned"] / grp["Total"] * 100).round(1)
        grp["Retained"]     = grp["Total"] - grp["Churned"]
        if isp_map:
            grp[group_col] = grp[group_col].map(ISP_LABEL)
        return grp

    # Contract
    st.subheader("Churn Rate by Contract Type")
    cg = churn_rate_bar("Contract", "Contract")
    fc1, fc2 = st.columns(2)
    with fc1:
        fig_cg = px.bar(cg, x="Contract", y="Churn_Rate_%",
                        color="Churn_Rate_%",
                        color_continuous_scale=[[0,C_RETAIN],[1,C_CHURN]],
                        title="Churn Rate (%) by Contract Type",
                        labels={"Churn_Rate_%":"Churn Rate (%)","Contract":"Contract Type"},
                        text=cg["Churn_Rate_%"].map(lambda x: f"{x:.1f}%"))
        fig_cg.update_traces(textposition="outside")
        fig_cg.update_coloraxes(showscale=False)
        st.plotly_chart(fig_cg, width="stretch")
        caption(f"Month-to-month contract customers churn at {cg[cg['Contract']=='Month-to-month']['Churn_Rate_%'].values[0]:.1f}%, "
                f"compared to {cg[cg['Contract']=='Two year']['Churn_Rate_%'].values[0]:.1f}% for two-year contracts. "
                "Longer commitment periods are strongly associated with lower churn.")
    with fc2:
        fig_cg2 = px.bar(cg, x="Contract", y=["Churned","Retained"],
                         barmode="stack",
                         title="Churned vs Retained by Contract Type",
                         labels={"value":"Customers","Contract":"Contract Type","variable":"Status"},
                         color_discrete_map={"Churned": C_CHURN, "Retained": C_RETAIN})
        st.plotly_chart(fig_cg2, width="stretch")
        caption("Stacked bar showing absolute counts of churned (red) and retained (blue) customers per contract type.")

    st.divider()

    # Tenure group
    st.subheader("Churn Rate by Tenure Group")
    tg = churn_rate_bar("Tenure_Group", "Tenure Group")
    tg["Tenure_Group"] = tg["Tenure_Group"].astype(str)
    fig_tg = px.bar(tg, x="Tenure_Group", y="Churn_Rate_%",
                    color="Churn_Rate_%",
                    color_continuous_scale=[[0,C_RETAIN],[1,C_CHURN]],
                    title="Churn Rate (%) by Tenure Group",
                    labels={"Churn_Rate_%":"Churn Rate (%)","Tenure_Group":"Tenure Group"},
                    text=tg["Churn_Rate_%"].map(lambda x: f"{x:.1f}%"))
    fig_tg.update_traces(textposition="outside")
    fig_tg.update_coloraxes(showscale=False)
    st.plotly_chart(fig_tg, width="stretch")
    caption("Customers in their first 12 months (0–12 months tenure) have the highest churn rate. "
            "Churn rate decreases sharply as tenure increases. "
            "Customers who have been with the company for 4+ years (49+ months) rarely churn.")
    st.divider()

    # Tech Support
    st.subheader("Churn Rate by Tech Support Subscription")
    ts_g = df.groupby("TechSupport")["Churn_Binary"].agg(Total="count", Churned="sum").reset_index()
    ts_g["Churn_Rate_%"] = (ts_g["Churned"] / ts_g["Total"] * 100).round(1)
    fig_ts = px.bar(ts_g, x="TechSupport", y="Churn_Rate_%",
                    color="Churn_Rate_%",
                    color_continuous_scale=[[0,C_RETAIN],[1,C_CHURN]],
                    title="Churn Rate (%) by Tech Support Status",
                    labels={"Churn_Rate_%":"Churn Rate (%)","TechSupport":"Tech Support"},
                    text=ts_g["Churn_Rate_%"].map(lambda x: f"{x:.1f}%"))
    fig_ts.update_traces(textposition="outside")
    fig_ts.update_coloraxes(showscale=False)
    st.plotly_chart(fig_ts, width="stretch")
    caption("Customers with no tech support subscription churn at ~41.6%, "
            "compared to ~15.2% for those who subscribe to tech support. "
            "'No internet service' customers have the lowest churn (~7.4%) as they typically have simpler service needs.")
    st.divider()

    # Online Security
    st.subheader("Churn Rate by Online Security Subscription")
    os_g = df.groupby("OnlineSecurity")["Churn_Binary"].agg(Total="count", Churned="sum").reset_index()
    os_g["Churn_Rate_%"] = (os_g["Churned"] / os_g["Total"] * 100).round(1)
    fig_os = px.bar(os_g, x="OnlineSecurity", y="Churn_Rate_%",
                    color="Churn_Rate_%",
                    color_continuous_scale=[[0,C_RETAIN],[1,C_CHURN]],
                    title="Churn Rate (%) by Online Security Subscription",
                    labels={"Churn_Rate_%":"Churn Rate (%)","OnlineSecurity":"Online Security"},
                    text=os_g["Churn_Rate_%"].map(lambda x: f"{x:.1f}%"))
    fig_os.update_traces(textposition="outside")
    fig_os.update_coloraxes(showscale=False)
    st.plotly_chart(fig_os, width="stretch")
    caption("Customers without online security subscription churn at ~41.8%, "
            "compared to ~14.6% for subscribers. "
            "This is one of the strongest service-level associations with churn in the dataset.")


# ════════════════════════════════════════════════════════════════
# SECTION 7 — CHURN DRIVERS
# ════════════════════════════════════════════════════════════════
elif page == "🔎 Churn Drivers":
    st.title("🔎 Churn Drivers & Potential Contributing Factors")
    st.info(
        "⚠️ **Important Academic Note:** The original dataset does not contain verified customer "
        "cancellation reasons. All factors below are **potential statistical associations** "
        "identified from observable data patterns. They are NOT confirmed reasons why customers left. "
        "Do not interpret these as proven causes of churn."
    )
    st.divider()

    churned_df = df[df["Churn"] == "Yes"].copy()
    if len(churned_df) == 0:
        st.warning("No churned customers in the current filter selection.")
        st.stop()

    # Churn Reason breakdown
    st.subheader("Highest-Priority Potential Factor per Churned Customer")
    st.markdown(
        "Each churned customer was assigned a **single highest-priority potential factor** "
        "based on observable characteristics. This is for analysis convenience — "
        "most churned customers have multiple applicable factors."
    )
    cr_df = churned_df["Churn_Reason"].value_counts().reset_index()
    cr_df.columns = ["Potential_Factor", "Count"]
    cr_df["Percentage"] = (cr_df["Count"] / len(churned_df) * 100).round(1)

    fig_cr = px.bar(
        cr_df.sort_values("Count"),
        x="Count", y="Potential_Factor", orientation="h",
        color="Count",
        color_continuous_scale=[[0, C_RETAIN], [1, C_CHURN]],
        title="Potential Churn Reason Categories — Churned Customers Only",
        labels={"Count": "Number of Churned Customers", "Potential_Factor": "Potential Factor"},
        text=cr_df.sort_values("Count")["Percentage"].map(lambda x: f"{x:.1f}%"),
    )
    fig_cr.update_traces(textposition="outside")
    fig_cr.update_coloraxes(showscale=False)
    fig_cr.update_layout(margin=dict(l=230), height=380)
    st.plotly_chart(fig_cr, width="stretch")
    caption(
        f"Among {len(churned_df):,} churned customers, the most frequently applicable highest-priority factor "
        "is 'Electronic Check Payment' — observed for 1,071 customers (57.3%). "
        "This reflects the statistical pattern that electronic check users have the highest churn rate. "
        "It does NOT mean electronic check caused them to leave."
    )

    st.divider()
    # All factors frequency
    st.subheader("Frequency of All Applicable Contributing Factors")
    st.markdown(
        "Since a customer can have **multiple** applicable factors, "
        "this chart counts how often each factor appears across all churned customers."
    )
    all_factors = []
    for val in churned_df["Contributing_Factors"].dropna():
        if val not in ("No Factors", "Unknown"):
            all_factors.extend([f.strip() for f in str(val).split("|")])

    if all_factors:
        fc_series = pd.Series(all_factors).value_counts().reset_index()
        fc_series.columns = ["Factor", "Count"]
        fc_series["Pct"] = (fc_series["Count"] / len(churned_df) * 100).round(1)
        fig_af = px.bar(
            fc_series.sort_values("Count"),
            x="Count", y="Factor", orientation="h",
            color="Count",
            color_continuous_scale=[[0, C_RETAIN], [1, C_CHURN]],
            title="Frequency of Each Contributing Factor Among Churned Customers",
            labels={"Count": "Number of Churned Customers with this Factor", "Factor": "Factor"},
            text=fc_series.sort_values("Count")["Pct"].map(lambda x: f"{x:.1f}%"),
        )
        fig_af.update_traces(textposition="outside")
        fig_af.update_coloraxes(showscale=False)
        fig_af.update_layout(margin=dict(l=250), height=440)
        st.plotly_chart(fig_af, width="stretch")
        caption(
            "Percentage labels show what proportion of churned customers have each factor. "
            "Month-to-Month Contract and No Online Security appear as factors for the largest share of churned customers. "
            "Again — these are statistical associations, not confirmed reasons."
        )

    st.divider()
    # Factor count distribution
    st.subheader("How Many Factors Apply to Each Churned Customer?")
    fc_counts = churned_df["Factor_Count"].value_counts().sort_index().reset_index()
    fc_counts.columns = ["Factor_Count", "Customers"]
    fig_fc = px.bar(
        fc_counts, x="Factor_Count", y="Customers",
        color="Factor_Count",
        color_continuous_scale="Reds",
        title="Number of Contributing Factors per Churned Customer",
        labels={"Factor_Count": "Number of Factors Applicable", "Customers": "Number of Churned Customers"},
        text="Customers",
    )
    fig_fc.update_traces(textposition="outside")
    fig_fc.update_coloraxes(showscale=False)
    st.plotly_chart(fig_fc, width="stretch")
    multi = int((churned_df["Factor_Count"] > 1).sum())
    caption(
        f"{multi:,} out of {len(churned_df):,} churned customers ({multi/len(churned_df)*100:.1f}%) "
        "have 2 or more applicable potential factors. "
        "This shows that churn is typically associated with a combination of characteristics, not a single factor."
    )




# ════════════════════════════════════════════════════════════════
# SECTION 8 — GRAPHICAL ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "📊 Graphical Analysis":
    st.title("📊 Graphical Analysis")
    st.divider()

    # ── SCATTER PLOT ─────────────────────────────────────────
    st.subheader("1. Scatter Plot — Customer Tenure vs Monthly Charges")
    sample_df = df.sample(min(2000, len(df)), random_state=42)
    fig_sc = px.scatter(
        sample_df, x="tenure", y="MonthlyCharges",
        color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        opacity=0.40,
        title="Customer Tenure (Months) vs Monthly Charges (USD)",
        labels={"tenure": "Tenure (Months)", "MonthlyCharges": "Monthly Charges (USD)", "Churn": "Churn"},
    )
    fig_sc.update_traces(marker=dict(size=4))
    fig_sc.update_layout(
        xaxis_title="Tenure (Months)",
        yaxis_title="Monthly Charges (USD)",
        legend_title="Churn Status",
    )
    st.plotly_chart(fig_sc, width="stretch")
    caption(
        f"Each dot = one customer (sample of {len(sample_df):,}). "
        "Red = churned, Blue = retained. "
        "Churned customers (red) cluster at lower tenure and higher charges — suggesting new customers paying more are more likely to leave."
    )
    st.divider()

    # ── HISTOGRAM: TENURE ────────────────────────────────────
    st.subheader("2. Histogram — Tenure Distribution")
    fig_th = px.histogram(
        df, x="tenure", color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        nbins=36, barmode="overlay", opacity=0.72,
        title="Distribution of Customer Tenure (Months)",
        labels={"tenure": "Tenure (Months)", "count": "Number of Customers"},
        marginal="box",
    )
    fig_th.update_layout(xaxis_title="Tenure (Months)", yaxis_title="Number of Customers")
    st.plotly_chart(fig_th, width="stretch")
    med_c = df[df["Churn"]=="Yes"]["tenure"].median()
    med_r = df[df["Churn"]=="No"]["tenure"].median()
    caption(
        f"The histogram shows how long customers have been with the company. "
        f"Churned customers (red) are heavily concentrated in the first 12 months, "
        f"with a median tenure of {med_c:.0f} months. "
        f"Retained customers (blue) are more evenly spread, with a median tenure of {med_r:.0f} months."
    )
    st.divider()

    # ── BOX PLOT: MONTHLY CHARGES ────────────────────────────
    st.subheader("3. Box Plot — Monthly Charges Comparison")
    fig_mb = px.box(
        df, x="Churn", y="MonthlyCharges", color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        points="outliers",
        title="Monthly Charges (USD) by Churn Status",
        labels={"Churn": "Churn Status", "MonthlyCharges": "Monthly Charges (USD)"},
    )
    fig_mb.update_xaxes(ticktext=["Retained (Churn = No)", "Churned (Churn = Yes)"], tickvals=["No", "Yes"])
    fig_mb.update_layout(yaxis_title="Monthly Charges (USD) — amount billed per month")
    st.plotly_chart(fig_mb, width="stretch")
    mc_c = df[df["Churn"]=="Yes"]["MonthlyCharges"].mean()
    mc_r = df[df["Churn"]=="No"]["MonthlyCharges"].mean()
    caption(
        f"The box plot shows the spread of monthly charges for churned vs retained customers. "
        f"The median and interquartile range are higher for churned customers. "
        f"Average monthly charge: churned = ${mc_c:.2f}, retained = ${mc_r:.2f}. "
        "The dots beyond the whiskers are outlier values (unusually high or low charges)."
    )
    st.divider()

    # ── STACKED BAR: CONTRACT × CHURN ────────────────────────
    st.subheader("4. Stacked Bar Chart — Contract Type and Churn")
    cst = df.groupby(["Contract", "Churn"]).size().reset_index(name="Count")
    fig_cst = px.bar(
        cst, x="Contract", y="Count", color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        barmode="stack",
        title="Customer Count by Contract Type (Stacked by Churn Status)",
        labels={"Count": "Number of Customers", "Contract": "Contract Type", "Churn": "Churn Status"},
    )
    st.plotly_chart(fig_cst, width="stretch")
    caption("Each bar represents all customers in a contract type. "
            "Red portion = churned customers; Blue portion = retained. "
            "Month-to-month contracts have the highest total customers and the most churned customers.")
    st.divider()

    # ── CORRELATION HEATMAP ──────────────────────────────────
    st.subheader("5. Correlation Heatmap — Numerical Variables")
    num_h = ["tenure", "MonthlyCharges", "TotalCharges", "Churn_Binary", "SeniorCitizen"]
    corr_h = df[num_h].corr(method="pearson").round(3)
    fig_hm = px.imshow(
        corr_h, text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
        title="Pearson Correlation Heatmap — Numerical Variables",
        aspect="auto",
    )
    fig_hm.update_layout(
        xaxis_title="Variable", yaxis_title="Variable",
        coloraxis_colorbar_title="Correlation",
    )
    st.plotly_chart(fig_hm, width="stretch")
    caption(
        "Each cell shows the Pearson correlation coefficient between two variables. "
        "Values range from -1 (perfect negative) through 0 (no linear relationship) to +1 (perfect positive). "
        "Notable: tenure and TotalCharges have a strong positive correlation (r ≈ 0.83) — expected, as longer-tenured customers pay more in total. "
        "tenure and Churn_Binary have a negative correlation (r ≈ -0.35), confirming that longer-tenured customers churn less."
    )
    st.divider()

    # ── LINE GRAPH: MONTHLY CHARGES ──────────────────────────
    st.subheader("6. Monthly Charges — Churned vs Retained Customers")
    # Build average monthly charges per $5 charge band for churned and retained
    mc_bins = list(range(0, 125, 5))
    mc_labels = [f"{b}" for b in mc_bins[:-1]]
    df_line = df.copy()
    df_line["Charge_Band"] = pd.cut(df_line["MonthlyCharges"], bins=mc_bins, labels=mc_labels, right=False)
    mc_line = (
        df_line.groupby(["Charge_Band", "Churn"], observed=True)
        .size()
        .reset_index(name="Customers")
    )
    mc_line["Charge_Band"] = mc_line["Charge_Band"].astype(str)
    fig_line = px.line(
        mc_line,
        x="Charge_Band",
        y="Customers",
        color="Churn",
        color_discrete_map={"Yes": C_CHURN, "No": C_RETAIN},
        markers=True,
        title="Monthly Charges Distribution — Churned vs Retained Customers",
        labels={
            "Charge_Band": "Monthly Charges Band (USD)",
            "Customers": "Number of Customers",
            "Churn": "Churn Status",
        },
    )
    fig_line.update_layout(
        xaxis_title="Monthly Charges (USD)",
        yaxis_title="Number of Customers",
        legend_title="Churn Status",
        xaxis=dict(tickangle=-45),
    )
    fig_line.for_each_trace(
        lambda t: t.update(name="Churned (Yes)" if t.name == "Yes" else "Retained (No)")
    )
    st.plotly_chart(fig_line, width="stretch")
    mc_c = df[df["Churn"] == "Yes"]["MonthlyCharges"].mean()
    mc_r = df[df["Churn"] == "No"]["MonthlyCharges"].mean()
    caption(
        f"Each point shows the number of customers in a $5 monthly-charge band. "
        f"Red line = churned customers, Blue line = retained customers. "
        f"Retained customers peak in the $20–$30 range, while churned customers concentrate in the $70–$100 range. "
        f"Average monthly charge: churned = ${mc_c:.2f}, retained = ${mc_r:.2f}."
    )





# ── FOOTER ────────────────────────────────────────────────────
st.divider()
st.caption(
    "Customer Churn Analytics Dashboard · MCA Academic Project · "
    "IBM Telco Dataset (7,043 records) · "
    "Python · Streamlit · Plotly · Pandas · NumPy · SciPy  |  "
    "⚠️ All churn factors are potential statistical associations — not confirmed cancellation reasons."
)
