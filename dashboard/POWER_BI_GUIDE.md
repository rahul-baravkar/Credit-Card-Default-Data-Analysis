# Power BI dashboard: Credit Card Default

Power BI Desktop is Windows only (use a college lab PC or a Windows laptop). It takes about an hour.

## 1. Load the data
1. Run the notebook once so `data/processed/credit_default_clean.csv` exists.
2. Power BI Desktop → **Get data → Text/CSV** → pick that file → **Load**.

## 2. Measures (Modeling → New measure)
```DAX
Customers = COUNTROWS(credit_default_clean)
Defaulters = SUM(credit_default_clean[is_default])
Default Rate = DIVIDE([Defaulters], [Customers])
Avg Credit Limit = AVERAGE(credit_default_clean[credit_limit])
```
Set **Default Rate** to Percentage format with 1 decimal.

## 3. Page layout (one page)
| Position | Visual | Fields |
|---|---|---|
| Top row | 4 Card visuals | Customers, Defaulters, Default Rate, Avg Credit Limit |
| Middle left | Clustered column chart | X: months_delayed, Y: Default Rate |
| Middle right | Clustered column chart | X: repay_status_sep, Y: Default Rate |
| Bottom left | Clustered bar chart | Y: limit_band, X: Default Rate |
| Bottom right | Matrix | Rows: age_band, Columns: limit_band, Values: Default Rate (add conditional formatting → background color) |
| Left side | Slicers | gender, education, marital_status |

Sort `repay_status_sep` in this order: No card use, Paid in full, Paid minimum, 1 month late, 2 months late, 3+ months late. Sort `limit_band` by credit limit.

## 4. Save
Save as `dashboard/credit_default_dashboard.pbix`, take a screenshot of the page, save it as `dashboard/dashboard.png`, and add it to the README.
