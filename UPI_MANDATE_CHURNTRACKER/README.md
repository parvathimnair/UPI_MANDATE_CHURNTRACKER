# Customer Churn Analytics
## Telco Customer Churn — Statistical Analysis and Data Visualization

---

## 1. Project Introduction

This is an academic Data Analytics project that analyses the **IBM Telco Customer Churn dataset** to identify patterns and potential contributing factors associated with customer churn in a telecommunications company.

The project covers the full analytics pipeline — data cleaning, statistical analysis, feature engineering, Python visualisations, and Tableau dashboard preparation — using real data and reproducible Python code.

---

## 2. Problem Statement

Customer churn represents a significant cost to telecom service providers. This project systematically analyses 7,043 customer records to identify which customer characteristics are most frequently associated with service cancellation. All findings are presented as data-derived associations and do **not** claim to establish causal relationships.

---

## 3. Project Objectives

1. Analyse the overall churn rate and its distribution across customer segments.
2. Identify attributes most frequently associated with churn using EDA.
3. Examine the relationship between contract type, payment method, monthly charges, tenure, and churn status.
4. Assess whether the absence of tech support and online security correlates with higher churn.
5. Investigate differences in churn across internet service types.
6. Produce professional visualisations suitable for academic reporting.
7. Summarise observations that could inform customer retention strategies.

---

## 4. Dataset Description

| Attribute | Value |
|---|---|
| Source | IBM Watson Analytics — Telco Customer Churn |
| Total records | 7,043 customers |
| Original columns | 21 |
| Enhanced columns | 23 (+ Churn_Reason, Contributing_Factors) |
| Cleaned columns | 28 (+ 5 derived features) |
| Churn = Yes | 1,869 (26.5%) |
| Churn = No | 5,174 (73.5%) |

**Key columns used in analysis:**

| Column | Description |
|---|---|
| Churn | Whether customer churned (Yes/No) — target variable |
| Contract | Contract type (Month-to-month / One year / Two year) |
| PaymentMethod | Payment method used |
| tenure | Months with the company |
| MonthlyCharges | Current monthly charge (USD) |
| TotalCharges | Total charged over customer lifetime (USD) |
| InternetService | Internet service type |
| TechSupport | Whether customer has tech support |
| OnlineSecurity | Whether customer has online security |
| Churn_Reason | Highest-priority potential contributing factor (derived) |
| Contributing_Factors | All applicable potential factors (derived, pipe-separated) |

---

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.x | Data analysis and scripting |
| Pandas | Data loading, cleaning, transformation |
| NumPy | Numerical operations and threshold calculations |
| SciPy | Statistical testing (chi-square, Mann-Whitney U) |
| Matplotlib | Static chart generation |
| Seaborn | Statistical visualisations |
| Tableau | Interactive dashboard (see tableau/ folder) |

---

## 6. Project Structure

```
UPI_MANDATE_CHURNTRACKER/
│
├── Plan.md                          # Project plan and methodology
├── README.md                        # This file
│
├── data/
│   ├── original/
│   │   └── Telco-Customer-Churn.csv           # Original dataset (read-only)
│   ├── enhanced/
│   │   └── Telco-Customer-Churn-Enhanced.csv  # + Churn_Reason, Contributing_Factors
│   └── cleaned/
│       └── Telco-Customer-Churn-Cleaned.csv   # Cleaned + feature-engineered (28 cols)
│
├── src/
│   ├── data_cleaning.py             # Phase 2: Inspection, cleaning, feature engineering
│   ├── statistical_analysis.py      # Phase 3: Full statistical analysis + reports
│   └── visualization.py             # Phase 5: All 13 Matplotlib/Seaborn charts
│
├── visualizations/                  # 13 PNG chart files (auto-generated)
│
├── reports/
│   ├── churn_overview.csv           # Overall churn/retention statistics
│   ├── contract_analysis.csv        # Churn rates by contract type
│   ├── payment_analysis.csv         # Churn rates by payment method
│   ├── tenure_analysis.csv          # Tenure statistics and test results
│   ├── monthly_charges_analysis.csv # Monthly charge statistics and test results
│   ├── service_analysis.csv         # Churn rates by service type
│   ├── correlation_matrix.csv       # Pearson correlation matrix
│   ├── hypothesis_test_results.csv  # All statistical test results
│   ├── descriptive_statistics.csv   # Descriptive stats for numeric columns
│   └── project_findings.md          # Written findings and observations
│
├── tableau/
│   └── tableau_dashboard_guide.md   # Step-by-step Tableau dashboard instructions
│
└── enhance_churn_dataset.py         # Original dataset enhancement script
```

---

## 7. Installation Requirements

Install the required Python libraries using pip:

```bash
pip install pandas numpy scipy matplotlib seaborn
```

**Python version:** 3.9 or later recommended.

---

## 8. How to Execute the Project

Run the scripts **in order** from the project root directory:

### Step 1 — Data Cleaning and Feature Engineering

```bash
python src/data_cleaning.py
```

**Output:** `data/cleaned/Telco-Customer-Churn-Cleaned.csv`

### Step 2 — Statistical Analysis

```bash
python src/statistical_analysis.py
```

**Output:** All CSV report files in `reports/`

### Step 3 — Visualisations

```bash
python src/visualization.py
```

**Output:** 13 PNG chart files in `visualizations/`

---

## 9. Statistical Analysis Performed

| Analysis | Method | Result |
|---|---|---|
| Churn overview | Descriptive counts | 26.5% churn rate |
| Contract vs Churn | Chi-square test | chi2=1184.6, p<0.001 — Significant |
| Payment Method vs Churn | Chi-square test | chi2=648.1, p<0.001 — Significant |
| Tenure: Churned vs Retained | Mann-Whitney U | U=2,515,538, p<0.001 — Significant |
| Monthly Charges: Churned vs Retained | Mann-Whitney U | U=6,003,126, p<0.001 — Significant |
| Internet Service vs Churn | Chi-square test | chi2=732.3, p<0.001 — Significant |
| Tech Support vs Churn | Chi-square test | chi2=828.2, p<0.001 — Significant |
| Online Security vs Churn | Chi-square test | chi2=850.0, p<0.001 — Significant |
| Online Backup vs Churn | Chi-square test | chi2=601.8, p<0.001 — Significant |

> Mann-Whitney U was selected for numeric comparisons because tenure and MonthlyCharges distributions were confirmed to be non-normal (Shapiro-Wilk test, p<0.001).

---

## 10. Visualisations Created

| File | Description |
|---|---|
| `01_churn_distribution_pie.png` | Overall customer churn distribution |
| `02_churn_retention_bar.png` | Churn vs retention percentage bar chart |
| `03_churn_by_contract.png` | Churn count by contract type |
| `04_churn_by_payment_method.png` | Churn rate by payment method (horizontal bar) |
| `05_churn_by_tenure_group.png` | Churn by tenure group (grouped bar) |
| `06_monthly_charges_boxplot.png` | Monthly charges distribution by churn status |
| `07_churn_by_internet_service.png` | Churn by internet service type |
| `08_churn_by_tech_support.png` | Churn rate by tech support status |
| `09_churn_by_online_security.png` | Churn rate by online security status |
| `10_correlation_heatmap.png` | Pearson correlation matrix heatmap |
| `11_monthly_charges_kde.png` | Monthly charges KDE comparison |
| `12_tenure_distribution_violin.png` | Tenure violin plot by churn status |
| `13_contributing_factors.png` | Potential churn reason category breakdown |

---

## 11. Dashboard Description

The Tableau dashboard is organised into three sections:

| Dashboard | Contents |
|---|---|
| **Dashboard 1: Customer Overview** | KPI tiles (total, churned, retained, churn rate), churn by contract, churn by payment method, churn by tenure group |
| **Dashboard 2: Churn Drivers Analysis** | Monthly charges box plot, contract vs churn, payment method vs churn, tenure group analysis — with interactive filter actions |
| **Dashboard 3: Service & Factor Analysis** | Internet service, tech support, online security, senior citizen analysis, potential churn reason breakdown |

See `tableau/tableau_dashboard_guide.md` for complete step-by-step build instructions.

---

## 12. Key Findings Summary

*(Based on actual calculated statistics — see `reports/project_findings.md` for the full findings report.)*

1. **Overall churn rate is 26.5%** — 1,869 of 7,043 customers churned.
2. **Month-to-month contracts** have a 42.7% churn rate vs. 2.8% for two-year contracts.
3. **Electronic check payment** is associated with a 45.3% churn rate — the highest of all payment methods.
4. **Churned customers have significantly shorter tenure** — median 10 months vs. 38 months for retained customers (Mann-Whitney U, p<0.001).
5. **Fiber optic internet** customers churn at 41.9% vs. 7.4% for customers without internet service.
6. **Customers without tech support** churn at 41.6% vs. 15.2% for those with tech support.
7. **Customers without online security** churn at 41.8% vs. 14.6% for those with online security.
8. **Churned customers pay higher monthly charges** on average ($74.44 vs. $61.27, Mann-Whitney U, p<0.001).

> **Academic disclaimer:** All findings describe statistical associations observed in this dataset. They do not establish causal relationships and should not be interpreted as confirmed reasons for customer cancellations.

---

## 13. Project Limitations

1. **No actual exit survey data** — The dataset does not contain customers' stated reasons for leaving. All churn factors are derived from observable characteristics.
2. **Historical snapshot** — The dataset represents a point-in-time snapshot. Churn patterns may change over time.
3. **Single company** — Findings are specific to this fictional US telecom company and may not generalise to other operators or markets.
4. **Correlation vs causation** — All statistical tests identify associations, not causes.
5. **Missing TotalCharges** — 11 customers (0.16%) had missing TotalCharges values and were imputed using `MonthlyCharges × tenure`. As all 11 had tenure = 0, imputed TotalCharges = 0.
6. **SeniorCitizen encoding** — The original dataset encodes SeniorCitizen as 0/1 (not Yes/No like other binary columns). A `SeniorCitizen_Label` column has been added for consistency.

---

*Project version: 1.0*  
*Dataset: IBM Telco Customer Churn (7,043 records)*  
*Last updated: December 2026*
