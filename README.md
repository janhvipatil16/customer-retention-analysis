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
- Champions / loyal customers are 35% of customers (2,050 of 5,878) but contribute 76.5% of revenue.
- At risk customers (889) contributed 12.6% of revenue (about £2.2M) but last ordered 275 days ago on average.
- Lapsed / low customers are also 35% of the base but contribute only 6.4% of revenue.

![Cohort retention](results/retention.png)

## Recommendation
Prioritise a win-back campaign for At risk customers, and keep Champions engaged with loyalty benefits. Test the campaign against a control group that gets no offer.
