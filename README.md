# Credit Card Default Analysis

Which credit card customers are likely to miss next month's payment, and what in their payment history gives it away?

This project cleans a dataset of 30,000 credit card customers with Pandas, loads it into SQL, answers ten risk questions with SQL queries, and reports the results as charts and an Excel summary.

**Tools:** Python (Pandas, NumPy, Matplotlib), SQL (SQLite), Excel

## Data

[Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) from the UCI Machine Learning Repository: 30,000 customers of a Taiwanese card issuer, April to September 2005. Each row has the credit limit, demographics, six months of repayment status, bill amounts and payments, and whether the customer defaulted the next month. Amounts are in New Taiwan dollars (NT$).

## What I did

1. **Cleaning (Pandas).** Found undocumented category codes in `EDUCATION` (0, 5, 6) and `MARRIAGE` (0) and grouped them under "Others". Renamed the inconsistent columns (`PAY_0` to `PAY_1`, the target to `is_default`) and turned the coded values into readable labels.
2. **New features.** Number of late months out of six, credit utilization (latest bill / credit limit), share of the bill paid, and bands for age, credit limit and utilization.
3. **SQL analysis.** Loaded the clean table into SQLite and ran ten queries in [`sql/analysis_queries.sql`](sql/analysis_queries.sql): default rate by repayment status, late months, credit limit, utilization, age, education, gender and marital status, plus bill vs payment by outcome and the riskiest customer segments.
4. **Reporting.** Five charts in [`reports/charts`](reports/charts) and an Excel workbook with one sheet per query in [`reports/credit_default_summary.xlsx`](reports/credit_default_summary.xlsx).

## Findings

| | Default rate |
|---|---|
| All customers | **22.1%** |
| Never late in the last 6 months | 11.7% |
| Late in all 6 months | **70.3%** |
| Paid the latest bill in full | 16.8% |
| 2 months late on the latest bill | **69.1%** |
| Credit limit up to NT$50K | 31.8% |
| Credit limit over NT$500K | 11.2% |

- **Payment history is the strongest warning sign.** Customers who paid late in all six months defaulted six times as often as customers who were never late (70.3% vs 11.7%). One third of customers (33.6%) had at least one late month.
- **The latest bill matters most.** Being 2 months late on the September bill pushed the default rate to 69.1%, more than three times the overall rate.
- **Low credit limits carry more risk.** Default falls steadily from 31.8% (limit up to NT$50K) to 11.2% (over NT$500K). All six of the riskiest age and limit segments are in the lowest limit band.
- **Defaulters pay back less of what they owe.** On average they paid 28% of their bills over six months, against 36% for customers who did not default, on similar bill sizes.
- Age, gender and education make a much smaller difference (most groups fall between 19% and 27%).

**What a lender could do with this:** flag customers with two or more late months, or any account 2+ months behind on the latest bill, for early collection calls or a limit freeze. That group defaults at well over twice the average rate.

![Default rate by late months](reports/charts/02_months_delayed.png)
![Default rate by repayment status](reports/charts/01_repayment_status.png)

## Run it

```bash
pip install -r requirements.txt
jupyter notebook credit_default_analysis.ipynb
```

`analysis.py` has the same code as the notebook in plain Python. The raw data is in `data/raw/`; the notebook writes the cleaned CSV to `data/processed/`.

## Files

```
credit_default_analysis.ipynb   notebook with code, tables and charts
analysis.py                     same code as a plain Python script
sql/analysis_queries.sql        the ten SQL queries
reports/charts/                 PNG charts
reports/credit_default_summary.xlsx
dashboard/POWER_BI_GUIDE.md     steps to build the Power BI dashboard
data/raw/                       original UCI file
```
