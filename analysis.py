"""Customer retention and value analysis on UCI Online Retail II."""
import sqlite3, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

def load(path):
    if path.endswith(".csv"):
        df = pd.read_csv(path, encoding="utf-8", encoding_errors="replace")
    else:  # the Excel file has one sheet per year
        df = pd.concat(pd.read_excel(path, sheet_name=None).values())
    df.columns = [c.strip().replace(" ", "_").lower() for c in df.columns]
    return df

def clean(df):
    df = df.dropna(subset=["customer_id"]).drop_duplicates()
    df = df[~df["invoice"].astype(str).str.startswith("C")]  # cancellations
    df = df[(df["quantity"] > 0) & (df["price"] > 0)].copy()
    df["invoicedate"] = pd.to_datetime(df["invoicedate"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    df["revenue"] = df["quantity"] * df["price"]
    return df

COHORT_SQL = """
WITH orders AS (
  SELECT customer_id,
         CAST(strftime('%Y', invoicedate) AS INT) * 12
       + CAST(strftime('%m', invoicedate) AS INT) AS m
  FROM sales),
firsts AS (SELECT customer_id, MIN(m) AS first_m FROM orders GROUP BY customer_id)
SELECT printf('%d-%02d', (first_m - 1) / 12, (first_m - 1) % 12 + 1) AS cohort,
       m - first_m AS month_no,
       COUNT(DISTINCT o.customer_id) AS customers
FROM orders o JOIN firsts f USING (customer_id)
GROUP BY cohort, month_no
"""

RFM_SQL = """
SELECT customer_id,
       julianday((SELECT MAX(invoicedate) FROM sales)) - julianday(MAX(invoicedate)) AS recency,
       COUNT(DISTINCT invoice) AS frequency,
       SUM(revenue) AS monetary
FROM sales GROUP BY customer_id
"""

def segment(r):
    if r.r >= 3 and r.f >= 3: return "Champions / loyal"
    if r.r <= 2 and r.f >= 3: return "At risk"
    if r.r >= 3: return "New / promising"
    return "Lapsed / low"

def main(path):
    out = Path("results"); out.mkdir(exist_ok=True)
    db = sqlite3.connect(":memory:")
    clean(load(path)).to_sql("sales", db, index=False)

    c = pd.read_sql(COHORT_SQL, db).pivot(index="cohort", columns="month_no", values="customers")
    ret = c.div(c[0], axis=0)
    last = pd.read_sql("SELECT MAX(invoicedate) AS d FROM sales", db)["d"][0]
    last = pd.Period(last[:7], freq="M")
    for cohort in ret.index:  # months with no orders are 0, future months stay blank
        age = (last - pd.Period(cohort, freq="M")).n
        cols = [m for m in ret.columns if m <= age]
        ret.loc[cohort, cols] = ret.loc[cohort, cols].fillna(0)
    ret.to_csv(out / "retention.csv")
    plt.figure(figsize=(12, 8))
    plt.imshow(ret, aspect="auto", cmap="Blues", vmin=0, vmax=0.5)
    plt.colorbar(label="Share of cohort active")
    plt.yticks(range(len(ret)), ret.index)
    plt.xticks(range(len(ret.columns)), ret.columns)
    plt.xlabel("Months since first purchase"); plt.title("Cohort retention")
    plt.tight_layout(); plt.savefig(out / "retention.png", dpi=150); plt.close()

    rfm = pd.read_sql(RFM_SQL, db)
    score = lambda s: pd.qcut(s.rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    rfm["r"] = score(-rfm["recency"])
    rfm["f"] = score(rfm["frequency"])
    rfm["segment"] = rfm.apply(segment, axis=1)
    summary = rfm.groupby("segment").agg(
        customers=("customer_id", "count"), revenue=("monetary", "sum"),
        avg_revenue=("monetary", "mean"), avg_days_since_order=("recency", "mean"))
    summary["revenue_share_%"] = 100 * summary["revenue"] / summary["revenue"].sum()
    summary = summary.sort_values("revenue", ascending=False).round(1)
    summary.to_csv(out / "segments.csv")
    print(summary.to_string())

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python analysis.py online_retail_II.xlsx")
    main(sys.argv[1])
