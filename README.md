# Customer Purchase & Engagement Analysis
## Data Analyst Assessment — Foram Bhalsod

## Overview
Analysis of 500 customer purchase and engagement records (Jan–Dec 2024).
Goal: identify trends, patterns, and actionable business recommendations.

## Dataset
- 500 rows × 16 columns
- Customer segments: Premium, Standard, Basic
- Columns include: spend, visits, satisfaction, churn, acquisition channel
- 3 columns had missing values — handled with segment-based median imputation

## Tools Used
- Python 3.11 (pandas, matplotlib, seaborn, scipy, openpyxl)
- Microsoft Excel (for formatted workbook)

## Files in This Repository
- `data/customer_data.csv` — raw dataset
- `data/customer_data_clean.csv` — cleaned dataset
- `notebooks/analysis.py` — full Python analysis
- `build_excel.py` — Excel workbook builder
- `charts/` — all 5 visualization PNG files
- `Customer_Analytics_Assessment.xlsx` — formatted Excel workbook

## Data Cleaning Steps
1. Parsed purchase_date column to datetime format
2. Filled missing values using segment-grouped median imputation
3. Capped total_spend outliers at the 99th percentile
4. Created derived columns: spend_per_visit, high_value flag

## Key Insights

### Insight 1 — Premium concentration
Premium customers (22% of base) generate 42% of total revenue.
Churn is only 8% vs 40% for Basic. These customers are critical to protect.

### Insight 2 — Basic segment churn crisis
Basic segment churns at 40% — 5x higher than Premium.
Low satisfaction (avg 2.9/5) is the leading indicator.

### Insight 3 — Channel quality gap
Referral channel delivers highest avg spend per customer.
Paid Ads delivers highest churn — poor return on ad spend.

### Insight 4 — Seasonal revenue concentration
Q4 revenue is 66% above Q1. Business is over-reliant on one quarter.

### Insight 5 — Satisfaction predicts churn
Satisfaction score and churn have r = -0.17 correlation (statistically significant).
Low-satisfaction customers can be identified early and retained proactively.

## Business Recommendations

| # | Recommendation | Priority |
|---|---|---|
| 1 | Launch Premium loyalty programme + Standard→Premium upgrade campaign | High |
| 2 | 30-day Basic onboarding sequence + 14-day inactivity win-back trigger | High |
| 3 | Shift 20% of Paid Ads budget to referral incentive programme | High |
| 4 | Q1 promotional campaign to reduce seasonal revenue concentration | Medium |
| 5 | 48h post-purchase satisfaction survey with auto-escalation for scores ≤ 2 | Medium |

## How to Run the Analysis
```bash
pip install pandas matplotlib seaborn scipy openpyxl
python notebooks/analysis.py
python build_excel.py
```

## Author
Foram Bhalsod | MASc Computer Engineering | bhalsodf@gmail.com
