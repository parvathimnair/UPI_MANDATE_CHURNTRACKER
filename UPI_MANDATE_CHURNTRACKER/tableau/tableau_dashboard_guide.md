# Tableau Dashboard Guide
## Customer Churn Analytics — Telco Dataset

---

## Overview

This guide explains how to build the three-dashboard interactive Tableau workbook for the **Customer Churn Analytics** project.

**Primary data source:** `data/cleaned/Telco-Customer-Churn-Cleaned.csv`

> **Important:** Tableau Desktop is required to build and publish dashboards. This guide assumes Tableau Desktop 2022.1 or later. If you have Tableau Public, the steps are identical — save to Tableau Public instead of locally.

---

## Step 1 — Connect to the Data Source

1. Open **Tableau Desktop**.
2. On the Start screen, click **Text File** under "Connect".
3. Navigate to your project folder and open:
   `data/cleaned/Telco-Customer-Churn-Cleaned.csv`
4. Tableau will display the Data Source tab showing the column list.
5. Verify the following column types are set correctly:

| Column | Tableau Data Type |
|---|---|
| customerID | String (Dimension) |
| tenure | Number (Integer) |
| MonthlyCharges | Number (Decimal) |
| TotalCharges | Number (Decimal) |
| SeniorCitizen | Number (Integer) |
| Churn_Binary | Number (Integer) |
| All other columns | String (Dimension) |

6. Click **Sheet 1** to begin building views.

---

## Step 2 — Create Calculated Fields

Before building views, create these calculated fields (Analysis menu → Create Calculated Field):

### 2.1 Churn Rate (%)
```
SUM([Churn Binary]) / COUNT([Customer ID]) * 100
```
Name: `Churn Rate %`

### 2.2 Retention Rate (%)
```
(COUNT([Customer ID]) - SUM([Churn Binary])) / COUNT([Customer ID]) * 100
```
Name: `Retention Rate %`

### 2.3 Churned Count
```
SUM([Churn Binary])
```
Name: `Churned Count`

### 2.4 Retained Count
```
COUNT([Customer ID]) - SUM([Churn Binary])
```
Name: `Retained Count`

---

## Step 3 — Build Individual Sheets

Create a separate sheet for each view listed below, then combine them into dashboards.

---

### SHEET 1 — Total Customers KPI
- Drag `CustomerID` → Text shelf
- Change aggregation to `COUNT`
- Format as a large number text (KPI style)
- Title: **"Total Customers"**

### SHEET 2 — Churned Customers KPI
- Use the calculated field `Churned Count` → Text shelf
- Title: **"Churned Customers"**

### SHEET 3 — Retained Customers KPI
- Use the calculated field `Retained Count` → Text shelf
- Title: **"Retained Customers"**

### SHEET 4 — Churn Rate KPI
- Use the calculated field `Churn Rate %` → Text shelf
- Format as percentage, 1 decimal place
- Title: **"Churn Rate"**

### SHEET 5 — Churn by Contract Type (Bar Chart)
- Rows: `Contract`
- Columns: `Churn Rate %` (calculated field)
- Color: `Churn` dimension
- Chart type: Horizontal bar
- Sort: Descending by churn rate
- Title: **"Churn Rate by Contract Type"**

### SHEET 6 — Churn by Payment Method (Bar Chart)
- Rows: `PaymentMethod`
- Columns: `Churn Rate %`
- Sort: Descending
- Color: Use a diverging palette (high churn = red)
- Title: **"Churn Rate by Payment Method"**

### SHEET 7 — Churn by Tenure Group (Bar Chart)
- Rows: `Tenure_Group`
- Columns: `Churn Rate %`
- Color: `Churn`
- Sort: by tenure group order (0-12, 13-24, 25-48, 49+)
- Title: **"Churn Rate by Tenure Group"**

### SHEET 8 — Monthly Charges vs Churn (Box Plot)
- Columns: `Churn`
- Rows: `MonthlyCharges`
- Chart type: Box-and-Whisker Plot
  (Show Me → Box-and-Whisker)
- Color: `Churn`
- Title: **"Monthly Charges Distribution by Churn Status"**

### SHEET 9 — Internet Service Churn (Bar Chart)
- Rows: `InternetService`
- Columns: `Churn Rate %`
- Color: `InternetService`
- Title: **"Churn Rate by Internet Service"**

### SHEET 10 — Tech Support Churn (Bar Chart)
- Rows: `TechSupport`
- Columns: `Churn Rate %`
- Color: `TechSupport`
- Title: **"Churn Rate by Tech Support Subscription"**

### SHEET 11 — Online Security Churn (Bar Chart)
- Rows: `OnlineSecurity`
- Columns: `Churn Rate %`
- Color: `OnlineSecurity`
- Title: **"Churn Rate by Online Security Subscription"**

### SHEET 12 — Churn Reason Breakdown (Horizontal Bar)
- Filter: `Churn = Yes`
- Rows: `Churn_Reason`
- Columns: `COUNT(CustomerID)`
- Sort: Descending by count
- Title: **"Top Potential Churn Reason Categories (Churned Customers)"**
- Add annotation: *"Note: These are potential contributing factors, not confirmed cancellation reasons."*

### SHEET 13 — Senior Citizen Churn (Bar Chart)
- Rows: `SeniorCitizen_Label`
- Columns: `Churn Rate %`
- Color: `SeniorCitizen_Label`
- Title: **"Churn Rate by Senior Citizen Status"**

---

## Step 4 — Build Dashboard 1: Customer Overview

1. Click **New Dashboard** at the bottom of the screen.
2. Set size: **Fixed** → 1200 × 800 pixels (or Automatic).
3. Drag and arrange sheets in this layout:

```
┌──────────────┬──────────────┬──────────────┬──────────────┐
│   SHEET 1    │   SHEET 2    │   SHEET 3    │   SHEET 4    │
│  Total       │  Churned     │  Retained    │  Churn Rate  │
│  Customers   │  Customers   │  Customers   │     %        │
├──────────────┴──────────────┴──────────────┴──────────────┤
│                                                            │
│              SHEET 5 — Churn by Contract Type              │
│                                                            │
├─────────────────────────────┬──────────────────────────────┤
│  SHEET 6                    │  SHEET 7                     │
│  Churn by Payment Method    │  Churn by Tenure Group       │
└─────────────────────────────┴──────────────────────────────┘
```

4. Title the dashboard: **"Dashboard 1: Customer & Churn Overview"**
5. Add a text box at the bottom:
   > *"Source: IBM Telco Customer Churn Dataset | 7,043 customers"*

---

## Step 5 — Build Dashboard 2: Churn Analysis

1. Click **New Dashboard**.
2. Arrange sheets:

```
┌──────────────────────────────────────────────────────────┐
│          SHEET 8 — Monthly Charges Box Plot              │
├──────────────────────────┬───────────────────────────────┤
│ SHEET 5                  │ SHEET 6                       │
│ Churn by Contract        │ Churn by Payment Method       │
├──────────────────────────┴───────────────────────────────┤
│          SHEET 7 — Churn by Tenure Group                 │
└──────────────────────────────────────────────────────────┘
```

3. Add **Filter Actions**:
   - Dashboard → Actions → Add Action → Filter
   - Source: Sheet 5 (Contract)
   - Target: Sheets 6, 7, 8
   - Run action on: **Select**

4. Title: **"Dashboard 2: Churn Drivers Analysis"**

---

## Step 6 — Build Dashboard 3: Service Analysis

1. Click **New Dashboard**.
2. Arrange sheets:

```
┌──────────────────────┬───────────────────────────────────┐
│ SHEET 9              │ SHEET 10                          │
│ Internet Service     │ Tech Support                      │
├──────────────────────┼───────────────────────────────────┤
│ SHEET 11             │ SHEET 13                          │
│ Online Security      │ Senior Citizen                    │
├──────────────────────┴───────────────────────────────────┤
│          SHEET 12 — Churn Reason Breakdown               │
└──────────────────────────────────────────────────────────┘
```

3. Add a **Filter**: `InternetService` applied globally to all service sheets.
4. Title: **"Dashboard 3: Service & Factor Analysis"**

---

## Step 7 — Add Global Filters (Interactive Controls)

On each dashboard, add these filter controls:
1. Right-click `Contract` dimension → **Show Filter**
2. Right-click `InternetService` dimension → **Show Filter**
3. Right-click `Churn` dimension → **Show Filter**
4. Set filter style to **Single Value (Dropdown)** or **Multiple Values (List)**

---

## Step 8 — Formatting Tips

- Use a consistent color palette throughout:
  - **Churned / High Risk:** `#E05C5C` (soft red)
  - **Retained / Low Risk:** `#5B9BD5` (steel blue)
  - **Neutral:** `#AAAAAA` (grey)
- Set dashboard background to white (`#FFFFFF`).
- Use font: **Tableau Book** or **Segoe UI**, size 11–13.
- Add borders between dashboard sections for clarity.
- Remove gridlines from bar charts for a cleaner look.

---

## Step 9 — Save the Workbook

1. **File → Save As**
2. Navigate to your project's `tableau/` folder.
3. Save as: `Customer_Churn_Analytics.twbx`
   (`.twbx` packages the data with the workbook — no need to reconnect later.)

---

## Step 10 — Publish to Tableau Public (Optional)

1. Sign in to your Tableau Public account.
2. **Server → Tableau Public → Save to Tableau Public As...**
3. Name: `Customer Churn Analytics`
4. Set visibility: **Public** or **Private** as needed.

---

## Tableau-Ready Files

The following files are ready for direct import into Tableau:

| File | Purpose |
|---|---|
| `data/cleaned/Telco-Customer-Churn-Cleaned.csv` | Primary data source (28 columns, 7,043 rows) |
| `reports/contract_analysis.csv` | Pre-aggregated contract churn rates |
| `reports/payment_analysis.csv` | Pre-aggregated payment method churn rates |
| `reports/service_analysis.csv` | Pre-aggregated service churn rates |
| `reports/tenure_analysis.csv` | Tenure statistics |
| `reports/monthly_charges_analysis.csv` | Monthly charge statistics |

> **Tip:** For the KPI tiles and high-level charts, use the pre-aggregated CSVs. For the interactive drill-down views, use the full cleaned CSV.

---

## Important Academic Note

All dashboard views should include a subtitle or note:

> *"All churn factors shown are potential contributing factors based on observable data patterns. They are not confirmed cancellation reasons and do not imply causation."*
