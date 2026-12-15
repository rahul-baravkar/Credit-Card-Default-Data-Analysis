# %% [markdown]
# # Credit Card Default Analysis
#
# **Question:** Which credit card customers are most likely to miss next month's payment, and what warning signs show up in their history?
#
# **Data:** [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients), UCI Machine Learning Repository. 30,000 customers of a Taiwanese card issuer, April to September 2005. Amounts are in New Taiwan dollars (NT$).
#
# **Steps:**
# 1. Clean the raw data with Pandas (fix undocumented category codes, rename columns, add features).
# 2. Load it into a SQL database and answer business questions with SQL (`sql/analysis_queries.sql`).
# 3. Chart the main findings and export a summary Excel report.

# %%
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option("display.width", 140)
RAW = Path("data/raw/default of credit card clients.xls")
CLEAN = Path("data/processed/credit_default_clean.csv")
CHARTS = Path("reports/charts")
CHARTS.mkdir(parents=True, exist_ok=True)

# %% [markdown]
# ## 1. Load and inspect the raw data

# %%
raw = pd.read_excel(RAW, header=1)
print(raw.shape)
raw.head()

# %%
print("Missing values:", int(raw.isna().sum().sum()))
print("Duplicate IDs:", int(raw["ID"].duplicated().sum()))
print("Duplicate rows (ignoring ID):", int(raw.drop(columns="ID").duplicated().sum()))
for col in ["SEX", "EDUCATION", "MARRIAGE"]:
    print(col, raw[col].value_counts().sort_index().to_dict())

# %% [markdown]
# **Data quality issues found**
# - `EDUCATION` has codes 0, 5 and 6, which are not in the dataset documentation (1 = graduate school, 2 = university, 3 = high school, 4 = others).
# - `MARRIAGE` has code 0, also undocumented (1 = married, 2 = single, 3 = others).
# - Column names are inconsistent: repayment status jumps from `PAY_0` to `PAY_2`, and the target column name has spaces.
# - No missing values. A few rows are exact duplicates apart from the ID; these are kept because they are separate customers with the same figures.

# %% [markdown]
# ## 2. Clean the data

# %%
df = raw.copy()
df = df.rename(columns={"PAY_0": "PAY_1", "default payment next month": "is_default", "LIMIT_BAL": "credit_limit"})
df.columns = [c.lower() for c in df.columns]

# Map undocumented codes into the "Others" group
df["education"] = df["education"].replace({0: 4, 5: 4, 6: 4})
df["marriage"] = df["marriage"].replace({0: 3})

df["gender"] = df["sex"].map({1: "Male", 2: "Female"})
df["education"] = df["education"].map({1: "Graduate school", 2: "University", 3: "High school", 4: "Others"})
df["marital_status"] = df["marriage"].map({1: "Married", 2: "Single", 3: "Others"})

# Months are numbered from September (1) back to April (6)
months = ["sep", "aug", "jul", "jun", "may", "apr"]
pay_cols = [f"pay_{i}" for i in range(1, 7)]
bill_cols = [f"bill_amt{i}" for i in range(1, 7)]
amt_cols = [f"pay_amt{i}" for i in range(1, 7)]


def repayment_label(code):
    if code == -2:
        return "No card use"
    if code == -1:
        return "Paid in full"
    if code == 0:
        return "Paid minimum"
    if code >= 3:
        return "3+ months late"
    return f"{code} month{'s' if code > 1 else ''} late"


df["repay_status_sep"] = df["pay_1"].apply(repayment_label)
df["months_delayed"] = (df[pay_cols] > 0).sum(axis=1)

df["avg_bill_6m"] = df[bill_cols].mean(axis=1)
df["avg_payment_6m"] = df[amt_cols].mean(axis=1)
total_bill = df[bill_cols].clip(lower=0).sum(axis=1)
total_paid = df[amt_cols].sum(axis=1)
df["payment_ratio"] = np.where(total_bill > 0, (total_paid / total_bill.replace(0, np.nan)).clip(0, 1), 1.0)

df["utilization"] = df["bill_amt1"] / df["credit_limit"]
df["utilization_band"] = pd.cut(
    df["utilization"], bins=[-np.inf, 0, 0.3, 0.6, 0.9, np.inf],
    labels=["No balance", "Under 30%", "30-60%", "60-90%", "Over 90%"],
).astype(str)

df["limit_band"] = pd.cut(
    df["credit_limit"], bins=[0, 50_000, 100_000, 200_000, 300_000, 500_000, np.inf],
    labels=["Up to 50K", "50K-100K", "100K-200K", "200K-300K", "300K-500K", "Over 500K"],
).astype(str)

df["age_band"] = pd.cut(
    df["age"], bins=[20, 25, 30, 35, 40, 50, 60, 80],
    labels=["21-25", "26-30", "31-35", "36-40", "41-50", "51-60", "61+"],
).astype(str)

df = df.drop(columns=["sex", "marriage"])
df.to_csv(CLEAN, index=False)
print(df.shape)
df[["id", "credit_limit", "gender", "education", "marital_status", "age_band",
    "repay_status_sep", "months_delayed", "utilization_band", "is_default"]].head()

# %% [markdown]
# ## 3. Load into SQL and run the analysis queries
# The queries live in `sql/analysis_queries.sql`. SQLite is used here so the project runs without a database server; the same queries run on MySQL.

# %%
conn = sqlite3.connect(":memory:")
df.to_sql("customers", conn, index=False)

sql_text = Path("sql/analysis_queries.sql").read_text()
queries = {}
for block in re.split(r"^-- name: ", sql_text, flags=re.M)[1:]:
    name, body = block.split("\n", 1)
    queries[name.strip()] = body.strip()

results = {name: pd.read_sql(q, conn) for name, q in queries.items()}
list(results)

# %%
results["overall_default_rate"]

# %%
results["default_by_repayment_status"]

# %%
results["default_by_months_delayed"]

# %%
results["default_by_credit_limit"]

# %%
results["default_by_utilization"]

# %%
results["default_by_age_band"]

# %%
results["default_by_education"]

# %%
results["default_by_gender_and_marriage"]

# %%
results["bill_vs_payment_by_outcome"]

# %%
results["riskiest_segments"]

# %% [markdown]
# ## 4. Charts

# %%
overall = results["overall_default_rate"]["default_rate_pct"][0]


def bar_chart(data, x, title, filename, xlabel):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.bar(data[x].astype(str), data["default_rate_pct"], color="#2f5d8a")
    ax.axhline(overall, color="#c0392b", linestyle="--", linewidth=1, label=f"Overall {overall:.1f}%")
    ax.bar_label(bars, fmt="%.1f%%", fontsize=9)
    ax.set_title(title, fontsize=12, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Default rate (%)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    plt.xticks(rotation=0)
    plt.tight_layout()
    fig.savefig(CHARTS / filename, dpi=150)
    plt.show()


order = ["No card use", "Paid in full", "Paid minimum", "1 month late", "2 months late", "3+ months late"]
rs = results["default_by_repayment_status"].set_index("repay_status_sep").loc[order].reset_index()
bar_chart(rs, "repay_status_sep", "Default rate by latest repayment status", "01_repayment_status.png", "Status of September bill")

# %%
bar_chart(results["default_by_months_delayed"], "months_delayed",
          "Default rate by number of late months (last 6)", "02_months_delayed.png", "Months paid late")

# %%
bar_chart(results["default_by_credit_limit"], "limit_band",
          "Default rate by credit limit (NT$)", "03_credit_limit.png", "Credit limit")

# %%
bar_chart(results["default_by_utilization"], "utilization_band",
          "Default rate by credit utilization", "04_utilization.png", "Latest bill / credit limit")

# %%
bar_chart(results["default_by_age_band"], "age_band",
          "Default rate by age", "05_age.png", "Age band")

# %% [markdown]
# ## 5. Export the Excel summary report

# %%
report = Path("reports/credit_default_summary.xlsx")
with pd.ExcelWriter(report, engine="openpyxl") as xw:
    for name, table in results.items():
        sheet = name.replace("default_by_", "by_")[:31]
        table.to_excel(xw, sheet_name=sheet, index=False)
        ws = xw.sheets[sheet]
        ws.freeze_panes = "A2"
        for col in ws.columns:
            width = max(len(str(c.value)) for c in col if c.value is not None) + 2
            ws.column_dimensions[col[0].column_letter].width = min(width, 40)
print("Saved", report)

# %% [markdown]
# ## 6. Key numbers for the write-up

# %%
def rate(table, key_col, key):
    return float(table.loc[table[key_col] == key, "default_rate_pct"].iloc[0])


md = results["default_by_months_delayed"]
summary = {
    "customers": int(results["overall_default_rate"]["customers"][0]),
    "overall_default_rate": overall,
    "rate_paid_in_full": rate(rs, "repay_status_sep", "Paid in full"),
    "rate_2_months_late": rate(rs, "repay_status_sep", "2 months late"),
    "rate_0_late_months": rate(md, "months_delayed", 0),
    "rate_6_late_months": rate(md, "months_delayed", 6),
    "rate_limit_upto_50k": rate(results["default_by_credit_limit"], "limit_band", "Up to 50K"),
    "rate_limit_over_500k": rate(results["default_by_credit_limit"], "limit_band", "Over 500K"),
    "share_with_any_delay": round(100 * (df["months_delayed"] > 0).mean(), 1),
}
summary
