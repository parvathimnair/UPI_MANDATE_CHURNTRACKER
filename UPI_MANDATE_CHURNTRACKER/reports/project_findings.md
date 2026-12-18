# Project Findings Report
## Customer Churn Analytics — Telco Dataset

**Date:** December 2026  
**Dataset:** Telco-Customer-Churn-Cleaned.csv (7,043 records, 28 columns)  
**Analysis Tools:** Python 3, Pandas, NumPy, SciPy

> **Academic Disclaimer:** All findings in this report describe statistical associations observed in the IBM Telco Customer Churn dataset. They do not establish causal relationships between any variable and customer churn. No confirmed cancellation reasons are stated.

---

## 1. Overall Churn Statistics

| Metric | Value |
|---|---|
| Total customers | 7,043 |
| Churned customers | 1,869 |
| Retained customers | 5,174 |
| Churn rate | 26.5% |
| Retention rate | 73.5% |

**Observation:** Approximately one in four customers (26.5%) churned. This is a meaningful churn rate and suggests a worthwhile area for data-driven retention investigation.

---

## 2. Contract Type Analysis

| Contract Type | Customers | Churned | Churn Rate |
|---|---|---|---|
| Month-to-month | 3,875 | 1,655 | **42.7%** |
| One year | 1,473 | 166 | 11.3% |
| Two year | 1,695 | 48 | **2.8%** |

**Statistical Test:** Chi-square test — chi2 = 1,184.60, p < 0.001  
**Result:** Statistically significant association between contract type and churn.

**Observation:** Month-to-month contract customers churn at a rate 15 times higher than two-year contract customers. The flexibility of a month-to-month arrangement also makes it easier for customers to cancel without financial penalty. This is the most prominent pattern in the dataset.

---

## 3. Payment Method Analysis

| Payment Method | Customers | Churned | Churn Rate |
|---|---|---|---|
| Electronic check | 2,365 | 1,071 | **45.3%** |
| Mailed check | 1,612 | 308 | 19.1% |
| Bank transfer (automatic) | 1,544 | 258 | 16.7% |
| Credit card (automatic) | 1,522 | 232 | 15.2% |

**Statistical Test:** Chi-square test — chi2 = 648.14, p < 0.001  
**Result:** Statistically significant association between payment method and churn.

**Observation:** Electronic check users churn at 45.3% — nearly three times the rate of automatic payment users (approximately 15–17%). This may reflect differences in customer engagement levels: manual payment methods may indicate customers who are less committed to their service. However, this is an association and not a confirmed reason.

---

## 4. Tenure Analysis

| Metric | Churned | Retained |
|---|---|---|
| Average tenure (months) | 18.0 | 37.6 |
| Median tenure (months) | 10 | 38 |
| Churned with tenure <= 9 months | 923 (49.4% of churned) | — |

**Statistical Test:** Mann-Whitney U test — U = 2,515,538, p < 0.001  
**Result:** Statistically significant difference in tenure distributions between churned and retained customers.

**Observation:** Churned customers have a median tenure of only 10 months — less than a third of the 38-month median for retained customers. Almost half of all churned customers (49.4%) left within their first 9 months of service. This suggests that early customer experience may be important for retention, though the data does not reveal the specific reasons for early departure.

---

## 5. Monthly Charges Analysis

| Metric | All Customers | Churned | Retained |
|---|---|---|---|
| Average monthly charges | $64.76 | $74.44 | $61.27 |
| Median monthly charges | $70.35 | $79.65 | $64.43 |

**Churn Rate by Charge Tier:**

| Tier | Threshold | Customers | Churned | Churn Rate |
|---|---|---|---|---|
| Low | <= $50.20 | 2,327 | 367 | 15.8% |
| Medium | $50.21 – $83.20 | 2,324 | 684 | 29.4% |
| High | > $83.20 | 2,392 | 818 | **34.2%** |

**Statistical Test:** Mann-Whitney U test — U = 6,003,126, p < 0.001  
**Result:** Statistically significant difference in monthly charges between churned and retained customers.

**Observation:** Churned customers pay on average $13.17 more per month than retained customers. High-charge customers churn at more than twice the rate of low-charge customers. This may indicate price sensitivity, though it is also correlated with the type of service (e.g., Fiber optic users tend to have higher charges).

---

## 6. Internet Service Analysis

| Internet Service | Customers | Churned | Churn Rate |
|---|---|---|---|
| Fiber optic | 3,096 | 1,297 | **41.9%** |
| DSL | 2,421 | 459 | 19.0% |
| No internet service | 1,526 | 113 | 7.4% |

**Statistical Test:** Chi-square test — chi2 = 732.31, p < 0.001  
**Result:** Statistically significant association between internet service type and churn.

**Observation:** Fiber optic customers churn at 41.9% — the highest of all internet service categories. This may be related to the fact that Fiber optic is typically the premium-priced tier, and those customers also tend to pay higher monthly charges.

---

## 7. Technical Support and Online Security Analysis

### Technical Support

| TechSupport | Customers | Churned | Churn Rate |
|---|---|---|---|
| No | 3,473 | 1,446 | **41.6%** |
| Yes | 2,044 | 310 | 15.2% |
| No internet service | 1,526 | 113 | 7.4% |

**Statistical Test:** Chi-square test — chi2 = 828.20, p < 0.001  
**Result:** Statistically significant association.

### Online Security

| OnlineSecurity | Customers | Churned | Churn Rate |
|---|---|---|---|
| No | 3,498 | 1,461 | **41.8%** |
| Yes | 2,019 | 295 | 14.6% |
| No internet service | 1,526 | 113 | 7.4% |

**Statistical Test:** Chi-square test — chi2 = 850.00, p < 0.001  
**Result:** Statistically significant association.

**Observation:** Customers without tech support or online security subscriptions churn at approximately 41–42% — nearly three times the rate of customers with these add-ons. This is a consistent pattern across both services and suggests these add-ons may be associated with greater customer engagement or satisfaction. The relationship should not be interpreted as these add-ons preventing churn.

---

## 8. Correlation Analysis (Numeric Variables)

| Variable Pair | Pearson r | Interpretation |
|---|---|---|
| tenure vs Churn_Binary | -0.352 | Moderate negative — longer tenure associated with lower churn |
| MonthlyCharges vs Churn_Binary | +0.193 | Weak positive — higher charges slightly associated with higher churn |
| TotalCharges vs Churn_Binary | -0.198 | Weak negative — higher total charges associated with lower churn |
| tenure vs TotalCharges | +0.826 | Strong positive — expected (longer customers pay more in total) |

**Observation:** Tenure shows the strongest linear correlation with churn of the three numeric variables. TotalCharges correlates negatively with churn, which is expected because longer-tenured customers accumulate higher total charges and also churn less.

---

## 9. Potential Contributing Factors Summary

The `Churn_Reason` derived column assigns each churned customer a highest-priority potential factor:

| Churn_Reason Category | Churned Customers |
|---|---|
| Electronic Check Payment | 1,071 (57.3%) |
| Month-to-Month Contract | 661 (35.4%) |
| One-Year Contract | 102 (5.5%) |
| High Monthly Charges | 23 (1.2%) |
| No Internet Service | 5 (0.3%) |
| DSL Internet | 5 (0.3%) |
| No Tech Support | 1 (0.05%) |
| No Online Security | 1 (0.05%) |
| **Total** | **1,869** |

**Multiple factors:** 1,859 of 1,869 churned customers (99.5%) have two or more applicable potential contributing factors.

> **Important:** `Churn_Reason` stores the highest-priority single factor for dashboard display and filtering. `Contributing_Factors` stores the full set. Both are potential associations only.

---

## 10. Recommendations for Further Investigation

The following observations from the data suggest areas that may warrant further investigation by the telecom provider:

1. **Early customer experience** — The high proportion of early churners (tenure <= 9 months) suggests the first months of service may be critical. Exit interviews or surveys of recent churners would provide insight that this dataset cannot.

2. **Month-to-month contract customers** — This segment accounts for 88.6% of all churns. Targeted retention offers or incentives for longer-term contracts may be worth exploring.

3. **Electronic check users** — The high churn rate among manual payment users may indicate lower engagement. Encouraging these customers to switch to automatic payment could reduce administrative friction, though the data does not confirm this would reduce churn.

4. **Add-on service uptake** — The strong association between no tech support / no online security and high churn rates suggests these customers may be less engaged with the full service offering.

5. **Fiber optic pricing** — The high churn rate among Fiber optic users, combined with high average monthly charges, may warrant a pricing or value-perception review.

---

## 11. Data Limitations

1. No customer-stated reason for cancellation is available.
2. All factors are observational associations — none imply causation.
3. The dataset is a snapshot; it does not show customer behaviour over time.
4. 11 records (0.16%) had `TotalCharges` imputed from `MonthlyCharges × tenure`.
5. The dataset represents a single fictional US telecom company.

---

*Report generated from: Telco-Customer-Churn-Cleaned.csv*  
*All statistics calculated using Python, Pandas, NumPy, and SciPy.*
