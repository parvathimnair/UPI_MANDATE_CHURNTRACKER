# Customer Churn Analytics — Project Plan

---

## 1. Project Title

**Telco Customer Churn Analysis: Identifying Potential Contributing Factors Using Python and Tableau**

---

## 2. Problem Statement

Customer churn — the loss of existing subscribers to a telecommunications service — represents a significant and recurring cost to service providers. Acquiring a new customer is considerably more expensive than retaining an existing one. Despite this, many telecom companies lack a structured, data-driven understanding of which customer characteristics are most frequently associated with service cancellation.

This project addresses that gap by systematically analysing a real-world telecom customer dataset to identify patterns and potential contributing factors associated with churn. The findings are intended to support data-informed retention strategies, without making unsubstantiated causal claims about individual customer behaviour.

---

## 3. Project Background

The dataset used in this project is the publicly available **IBM Telco Customer Churn dataset**, which contains records for **7,043 customers** of a fictional US-based telecommunications company. Each record captures demographic attributes, subscribed services, contract and billing details, monthly and total charges, tenure, and whether the customer churned.

An enhanced version of the dataset has been prepared, adding two derived columns:

- **`Churn_Reason`** — A single concise category label representing the highest-priority potential contributing factor identified for each churned customer.
- **`Contributing_Factors`** — A pipe-separated list of all applicable potential contributing factors identified for each churned customer, based on data-driven classification thresholds.

Non-churned customers are assigned `Not Applicable` and `No Factors` respectively, as there is insufficient information to classify why a retained customer chose to stay.

> **Important note:** All classifications represent *potential contributing factors* derived from observable data patterns. They are not confirmed cancellation reasons and do not imply causation.

---

## 4. Project Objectives

1. Analyse the overall churn rate and its distribution across customer segments.
2. Identify customer attributes most frequently associated with churn using exploratory data analysis.
3. Examine the relationship between contract type, payment method, monthly charges, tenure, and churn status.
4. Assess whether the absence of technical support and online security services correlates with higher churn likelihood.
5. Investigate differences in churn behaviour across internet service types (Fiber optic, DSL, No service).
6. Produce clear, professional visualisations suitable for academic reporting and Tableau dashboard presentation.
7. Summarise actionable observations that could inform customer retention strategies.

---

## 5. Dataset Description

### 5.1 Source

IBM Sample Dataset — Telco Customer Churn  
Available via IBM Watson Analytics community and Kaggle.

### 5.2 Volume

| Attribute       | Value         |
|-----------------|---------------|
| Total records   | 7,043 rows    |
| Total columns   | 23 (21 original + 2 derived) |
| Churn = Yes     | 1,869 (26.5%) |
| Churn = No      | 5,174 (73.5%) |

### 5.3 Column Reference

| # | Column Name          | Type        | Description                                                   |
|---|----------------------|-------------|---------------------------------------------------------------|
| 1 | customerID           | String      | Unique customer identifier                                    |
| 2 | gender               | Categorical | Customer gender (Male / Female)                               |
| 3 | SeniorCitizen        | Binary      | Whether the customer is a senior citizen (1 = Yes, 0 = No)   |
| 4 | Partner              | Categorical | Whether the customer has a partner (Yes / No)                 |
| 5 | Dependents           | Categorical | Whether the customer has dependents (Yes / No)                |
| 6 | tenure               | Numeric     | Number of months the customer has been with the company       |
| 7 | PhoneService         | Categorical | Whether the customer has a phone service subscription         |
| 8 | MultipleLines        | Categorical | Whether the customer has multiple phone lines                 |
| 9 | InternetService      | Categorical | Internet service type (DSL / Fiber optic / No)                |
| 10 | OnlineSecurity      | Categorical | Whether the customer has online security add-on               |
| 11 | OnlineBackup        | Categorical | Whether the customer has online backup add-on                 |
| 12 | DeviceProtection    | Categorical | Whether the customer has device protection add-on             |
| 13 | TechSupport         | Categorical | Whether the customer has a tech support subscription          |
| 14 | StreamingTV         | Categorical | Whether the customer streams TV content                       |
| 15 | StreamingMovies     | Categorical | Whether the customer streams movies                           |
| 16 | Contract            | Categorical | Contract term type (Month-to-month / One year / Two year)     |
| 17 | PaperlessBilling    | Categorical | Whether the customer uses paperless billing                   |
| 18 | PaymentMethod       | Categorical | Payment method used by the customer                           |
| 19 | MonthlyCharges      | Numeric     | The customer's current monthly charge amount (USD)            |
| 20 | TotalCharges        | Numeric     | Total amount charged to the customer over their tenure (USD)  |
| 21 | Churn               | Categorical | Whether the customer churned (Yes / No) — target variable     |
| 22 | Churn_Reason        | Derived     | Highest-priority potential contributing factor (churned only) |
| 23 | Contributing_Factors| Derived     | All applicable potential factors, pipe-separated (churned only)|

### 5.4 Known Data Quality Notes

- `TotalCharges` contains **11 missing values**, corresponding to customers with zero or negligible tenure. These will be handled during the data cleaning phase.
- `SeniorCitizen` is encoded as an integer (0/1) rather than a string, requiring encoding consideration during analysis.
- `customerID` is a non-analytical identifier and will be excluded from modelling or aggregation steps.

---

## 6. Proposed Methodology

The project follows a structured analytics pipeline:

```
Raw Dataset
    │
    ▼
Data Cleaning & Preprocessing
    │
    ▼
Exploratory Data Analysis (EDA)
    │
    ▼
Feature Engineering & Derived Columns
    │
    ▼
Statistical Summaries & Visualisations
    │
    ▼
Tableau Dashboard
    │
    ▼
Findings & Recommendations Report
```

Each phase is described in detail in the sections that follow.

---

## 7. Data Cleaning and Preprocessing

The following preprocessing steps will be applied to the original dataset before analysis:

1. **Handle missing values in `TotalCharges`**
   - Inspect the 11 affected records.
   - Impute using `MonthlyCharges × tenure` where both values are present, or exclude the records if imputation is unreliable.

2. **Correct data types**
   - Convert `TotalCharges` from string/object to float (the raw CSV stores it as text in some rows).
   - Convert `SeniorCitizen` from integer (0/1) to a readable categorical label (`Yes` / `No`) for consistent visualisation.

3. **Standardise categorical labels**
   - Confirm consistent casing and spacing across all categorical columns.
   - Verify that values such as `"No internet service"` and `"No phone service"` are handled uniformly across add-on service columns.

4. **Remove non-analytical columns**
   - Exclude `customerID` from aggregation, correlation, and visualisation steps. Retain it in the dataset for record traceability.

5. **Validate derived columns**
   - Confirm that `Churn_Reason` and `Contributing_Factors` are populated for all churned customers and correctly set to `Not Applicable` / `No Factors` for non-churned customers.
   - Confirm zero missing values in both derived columns.

---

## 8. Exploratory Data Analysis (EDA)

The EDA phase will examine the dataset from multiple angles to surface patterns associated with churn.

### 8.1 Univariate Analysis

- Distribution of `tenure` (histogram)
- Distribution of `MonthlyCharges` and `TotalCharges` (histogram, boxplot)
- Frequency counts for all categorical variables (bar charts)
- Overall churn rate (pie or bar chart)

### 8.2 Bivariate Analysis — Churn vs. Key Variables

| Variable            | Analysis Type                              |
|---------------------|--------------------------------------------|
| Contract type       | Grouped bar chart; churn rate per category |
| Payment method      | Grouped bar chart; churn rate per category |
| Internet service    | Grouped bar chart; churn rate per category |
| MonthlyCharges      | Side-by-side boxplot (Churn Yes vs No)     |
| Tenure              | Side-by-side boxplot and KDE plot          |
| TechSupport         | Grouped bar chart; churn rate              |
| OnlineSecurity      | Grouped bar chart; churn rate              |
| SeniorCitizen       | Grouped bar chart; churn rate              |

### 8.3 Multivariate Analysis

- Heatmap of correlations between numeric variables (`tenure`, `MonthlyCharges`, `TotalCharges`)
- Churn rate segmented by Contract × Internet service (grouped or stacked bar)
- Churn rate segmented by Contract × Payment method
- Tenure distribution split by Contract type and Churn status

### 8.4 Derived Column Analysis

- Count of customers per `Churn_Reason` category (churned only)
- Distribution of the number of `Contributing_Factors` per churned customer
- Most common factor combinations among churned customers

---

## 9. Feature Engineering

The following derived or transformed features may be used during the analysis phase:

| Derived Feature        | Source Columns              | Purpose                                              |
|------------------------|-----------------------------|------------------------------------------------------|
| `SeniorCitizen_Label`  | SeniorCitizen               | Convert 0/1 to `No`/`Yes` for readable visualisation |
| `Churn_Binary`         | Churn                       | Convert `Yes`/`No` to 1/0 for numeric aggregation   |
| `Factor_Count`         | Contributing_Factors        | Count of `\|`-separated factors per churned customer |
| `Charges_Tier`         | MonthlyCharges              | Binned charge bands (Low / Medium / High) for grouping|
| `Tenure_Group`         | tenure                      | Binned tenure ranges (0–12 / 13–24 / 25–48 / 49+)   |

> These features are created for analytical and visualisation purposes only. They do not alter the underlying dataset records.

---

## 10. Technologies and Tools

| Tool / Library  | Purpose                                                                 |
|-----------------|-------------------------------------------------------------------------|
| **Python 3.x**  | Primary programming language for data analysis and scripting            |
| **Pandas**      | Data loading, cleaning, transformation, aggregation, and export         |
| **NumPy**       | Numerical operations, percentile and threshold calculations              |
| **Matplotlib**  | Base plotting library for static charts and figures                     |
| **Seaborn**     | Statistical visualisations — boxplots, heatmaps, distribution plots     |
| **Tableau**     | Interactive dashboard creation and presentation-ready visualisations    |

All Python work will be conducted in script (`.py`) or notebook (`.ipynb`) format within the project directory. The enhanced CSV dataset will serve as the primary data source for both Python analysis and Tableau import.

---

## 11. Proposed Visualisations and Dashboard

### 11.1 Python Visualisations (Matplotlib / Seaborn)

1. Overall churn rate — pie chart
2. Churn by contract type — grouped bar chart
3. Churn by payment method — grouped bar chart
4. Churn by internet service type — grouped bar chart
5. Monthly charges distribution by churn status — boxplot
6. Tenure distribution by churn status — KDE plot or violin plot
7. Churn by tech support status — bar chart
8. Churn by online security status — bar chart
9. Correlation heatmap — numeric columns
10. Churn rate by tenure group and contract type — stacked bar chart
11. Top `Churn_Reason` categories — horizontal bar chart
12. Distribution of contributing factor count per churned customer — histogram

### 11.2 Tableau Dashboard

The Tableau dashboard will be structured as a single, multi-view interactive dashboard with the following components:

| View                                   | Chart Type               |
|----------------------------------------|--------------------------|
| Overall KPIs (total customers, churn %, churned count) | KPI tiles |
| Churn by contract type                 | Bar chart                |
| Churn by payment method                | Bar chart                |
| Churn by internet service              | Bar chart                |
| Monthly charges vs. churn              | Box plot or scatter       |
| Tenure vs. churn                       | Histogram / area chart   |
| Churn_Reason category breakdown        | Horizontal bar chart     |
| Churn by senior citizen status         | Bar chart                |
| Interactive filter: Contract type      | Tableau filter control   |
| Interactive filter: Internet service   | Tableau filter control   |

The dashboard will be designed to allow stakeholders to filter by customer segment and explore churn patterns interactively.

---

## 12. Expected Outcomes

By the conclusion of this project, the following deliverables are expected:

1. **A cleaned and validated enhanced dataset** (`Telco-Customer-Churn-Enhanced.csv`) with 7,043 records and 23 columns, confirmed free of classification errors.

2. **A Python analysis script or notebook** containing reproducible EDA code, charts, and commentary.

3. **A set of static visualisations** produced in Matplotlib and Seaborn, suitable for inclusion in an academic report.

4. **A Tableau dashboard** presenting key churn patterns in an interactive and visually accessible format.

5. **A written findings report** summarising:
   - Which customer segments have the highest observed churn rates.
   - Which potential contributing factors are most frequently associated with churned customers.
   - Observations and data-supported recommendations for retention focus areas.

> **Academic integrity note:** All findings will be presented as data-derived observations and associations. No causal claims will be made about individual customer behaviour, and no personal data beyond the original dataset will be used.

---

## 13. Project Development Phases

| Phase | Description                                                        | Status      |
|-------|--------------------------------------------------------------------|-------------|
| 1     | Project planning and documentation (`Plan.md`)                     | ✅ Complete  |
| 2     | Dataset acquisition and initial inspection                         | ✅ Complete  |
| 3     | Dataset enhancement — derive `Churn_Reason` and `Contributing_Factors` | ✅ Complete  |
| 4     | Data cleaning and preprocessing                                    | 🔲 Pending  |
| 5     | Exploratory data analysis (EDA) — Python                           | 🔲 Pending  |
| 6     | Feature engineering and derived variables                          | 🔲 Pending  |
| 7     | Static visualisations — Matplotlib and Seaborn                     | 🔲 Pending  |
| 8     | Tableau dashboard design and publication                           | 🔲 Pending  |
| 9     | Findings report and academic writeup                               | 🔲 Pending  |

---

*Document version: 1.0 — Initial project plan*  
*Dataset: Telco-Customer-Churn-Enhanced.csv (7,043 records, 23 columns)*
