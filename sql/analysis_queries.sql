-- Credit Card Default Analysis: SQL queries
-- Table: customers (one row per credit card customer, built from the cleaned CSV)
-- Each query is separated by a line starting with "-- name:" so the notebook can run them one by one.
-- Written in standard SQL; runs on SQLite and MySQL.

-- name: overall_default_rate
SELECT COUNT(*)                                   AS customers,
       SUM(is_default)                            AS defaulters,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers;

-- name: default_by_repayment_status
-- Status of the most recent bill (September). Delays are in months.
SELECT repay_status_sep,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY repay_status_sep
ORDER BY default_rate_pct;

-- name: default_by_months_delayed
-- How many of the last 6 months the customer paid late.
SELECT months_delayed,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY months_delayed
ORDER BY months_delayed;

-- name: default_by_credit_limit
SELECT limit_band,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY limit_band
ORDER BY MIN(credit_limit);

-- name: default_by_utilization
-- Utilization = latest bill amount / credit limit.
SELECT utilization_band,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY utilization_band
ORDER BY MIN(utilization);

-- name: default_by_age_band
SELECT age_band,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY age_band
ORDER BY MIN(age);

-- name: default_by_education
SELECT education,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY education
ORDER BY default_rate_pct DESC;

-- name: default_by_gender_and_marriage
SELECT gender,
       marital_status,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY gender, marital_status
ORDER BY default_rate_pct DESC;

-- name: bill_vs_payment_by_outcome
-- Average 6-month bill and payment for defaulters vs non-defaulters.
SELECT CASE WHEN is_default = 1 THEN 'Defaulted' ELSE 'Did not default' END AS outcome,
       COUNT(*)                                   AS customers,
       ROUND(AVG(credit_limit), 0)                AS avg_credit_limit,
       ROUND(AVG(avg_bill_6m), 0)                 AS avg_monthly_bill,
       ROUND(AVG(avg_payment_6m), 0)              AS avg_monthly_payment,
       ROUND(100.0 * AVG(payment_ratio), 1)       AS avg_payment_to_bill_pct
FROM customers
GROUP BY outcome;

-- name: riskiest_segments
-- Age band x credit limit band combinations with at least 200 customers, ranked by default rate.
SELECT age_band,
       limit_band,
       COUNT(*)                                   AS customers,
       ROUND(100.0 * AVG(is_default), 2)          AS default_rate_pct
FROM customers
GROUP BY age_band, limit_band
HAVING COUNT(*) >= 200
ORDER BY default_rate_pct DESC
LIMIT 10;
