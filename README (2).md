# Customer Retention and Value Analysis

## Question
Which customers should a retailer spend its retention budget on?

## Data
[Online Retail II, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii). Download it and place `online_retail_II.xlsx` in this folder.

## Method
1. Remove rows without a customer ID, duplicates, cancellations and non-positive values.
2. Build monthly cohort retention with SQL (SQLite).
3. Score customers on recency and frequency, then compare segment revenue.

## Run
    pip install -r requirements.txt
    python analysis.py online_retail_II.xlsx

## Findings
_Add 3 findings from your own run, with `results/retention.png`._

## Recommendation
_Which segment to target, with what action, and how you would test it._

## Limitations
Revenue is past spend, not profit or predicted lifetime value. Cancellation rows are removed, but the original purchases they reverse remain. The first and last months need care: early cohorts may include older customers, and the last month may be incomplete.
