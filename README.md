# Customer Shopping Behavior Analytics 🛒

End-to-end analytics project on a 3,900-customer retail dataset. Six business analyses built across **SQL · Python · Excel · Power BI** — covering customer segmentation, product preferences, seasonal trends, repeat purchase behavior, top categories, and average order value.

![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas%20%7C%20matplotlib-3776AB?logo=python&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-formulas%20%7C%20charts-217346?logo=microsoftexcel&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%7C%20interactive-F2C811?logo=powerbi&logoColor=black)

---

## Power BI Dashboard

![Power BI Dashboard](powerbi/dashboard_preview.png)

*Interactive single-page executive dashboard. 7 KPI cards · 5 visuals · 3 slicers (Gender, Season, Subscription Status). Cross-filtering enabled — clicking any visual filters the entire page.*

The `.pbix` file is in [`powerbi/Customer_Shopping_Analytics.pbix`](powerbi/Customer_Shopping_Analytics.pbix) — open it in Power BI Desktop to interact with the dashboard live.

---

## TL;DR — Headline Findings

| Metric | Value |
|---|---|
| Total customers | 3,900 |
| Total revenue | $233,081 |
| Average order value (AOV) | $59.76 |
| Subscriber rate | 27.0% |
| Discount usage rate | 43.0% |
| Top category | Clothing (44.7% of revenue) |
| Top season | Fall ($60,018) |

**Six things the data says:**
1. **Spend is remarkably flat across age bands** — every group from Under 25 to 65+ averages within $1.60 of the overall $59.76 AOV. This isn't a "young vs old" story.
2. **Clothing dominates** — 44.7% of revenue and 1,737 of 3,900 orders. Outerwear is the laggard at 7.9%.
3. **Seasonality is mild but real** — Fall leads at $60,018, Summer trails at $55,777 (a ~7.6% gap). Fall and Winter share higher AOVs (~$60–$62) than Spring/Summer (~$58).
4. **Subscribers don't spend more per order** — both subscribers and non-subscribers sit near the $59.76 AOV. Subscription value here is loyalty, not basket size.
5. **Discounts don't lift basket size** — discounted orders average $59.28 vs $60.13 without. Suggests discounts pull demand forward rather than expand it.
6. **Premium shipping correlates with bigger baskets** — 2-Day ($60.73) and Express ($60.48) AOVs beat Standard ($58.46). Worth ~$2/order, modest but consistent.

---

## What's in the Repo

```
customer-shopping-analytics/
├── README.md                          ← you are here
├── data/
│   └── shopping_behavior.csv          ← source data (3,900 rows)
├── sql/
│   ├── 01_build_database.py           ← loads CSV into SQLite
│   └── 02_analysis_queries.sql        ← 18 analysis queries (commented)
├── python/
│   └── analysis.py                    ← full analysis + chart generation
├── charts/
│   └── *.png                          ← 6 generated chart files
├── excel/
│   └── Customer_Shopping_Analytics.xlsx  ← 7-sheet workbook with KPI dashboard
└── powerbi/
    ├── Customer_Shopping_Analytics.pbix  ← interactive dashboard file
    └── dashboard_preview.png          ← screenshot used above
```

---

## Dataset

**Source:** [Customer Shopping Trends](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset) (Kaggle), 3,900 rows × 18 columns. One row per customer (a customer-level snapshot, not a transaction log).

**Important data-model notes:**
- The dataset has no order date — only a `Season` field (Spring/Summer/Fall/Winter). So time-series analysis is **seasonal**, not monthly.
- "Repeat purchase" behavior is derived from the `Previous Purchases` count and `Frequency of Purchases` columns, not from counting multiple rows per customer.

These constraints are real for any analyst working with snapshot data — and the project shows how to work within them rather than misrepresent them.

---

## Methodology by Tool

### SQL (`sql/`)
18 queries organized by the six business questions. Uses CTEs, window functions (`RANK() OVER`), and multi-dimension aggregations. Run `01_build_database.py` first to load the CSV into a local SQLite database, then execute the queries in `02_analysis_queries.sql` against it.

### Python (`python/analysis.py`)
End-to-end analysis with `pandas` for aggregation and `matplotlib` for visualization. Generates 6 chart sets covering all six analyses.

### Excel (`excel/Customer_Shopping_Analytics.xlsx`)
7-sheet workbook:
- **Dashboard** — 8 KPI tiles (formula-driven, not hardcoded) + revenue charts
- **Segments** — age-band breakdown with formula-driven TOTAL row, plus subscriber comparison
- **Products** — top 15 items by units sold
- **Seasonal** — sales by season + season × category pivot
- **Loyalty** — loyalty tiers + stated frequency
- **AOV** — four AOV breakdowns (category, discount, payment, shipping)
- **Raw Data** — full dataset as an Excel Table for ad-hoc analysis

All KPIs use formulas pointing back to the Raw Data sheet, so updating the source data and recalculating refreshes everything automatically.

### Power BI (`powerbi/Customer_Shopping_Analytics.pbix`)
Single-page executive dashboard with:
- **7 KPI cards** — Total Customers, Total Revenue, AOV, Subscriber Rate, Discount Rate, Avg Rating, Avg Prior Purchases
- **5 interactive visuals** — Revenue by Category (donut), Revenue by Season (column), Customers by Age Band (bar), Revenue by Category × Gender (stacked column), Revenue by Item Purchased (treemap)
- **3 slicers** — Gender, Season, Subscription Status
- **Custom DAX measures** for Subscriber Rate, Discount Rate, and Revenue Share %
- **Calculated columns** for Age Band, Loyalty Tier, and Spend Tier

---

## How to Run the SQL Queries

```bash
# 1. Install dependencies
pip install pandas

# 2. Build the SQLite database from the CSV
python sql/01_build_database.py

# 3. Open data/shopping.db in DB Browser for SQLite (free, sqlitebrowser.org)
#    or query it via Python: sqlite3.connect('data/shopping.db')
#    Paste queries from sql/02_analysis_queries.sql to run them.
```

The Excel and Power BI files are ready to open directly — no setup required.

---

## Skills Demonstrated

- **SQL:** CTEs, window functions, multi-dimension grouping, indexing
- **Python:** pandas aggregation, matplotlib visualization, modular ETL
- **Excel:** formula-driven dashboards, multi-sheet structure, named tables, embedded charts
- **Power BI:** Power Query transformations, DAX measures, calculated columns, slicers, cross-filtering, executive dashboard design
- **Analytical thinking:** translating six business questions into specific cuts of data; honest framing of what the dataset can and can't answer; reconciling numbers across four independent tools

---

## Limitations & Honest Framing

This project was built as a portfolio demonstration on a public dataset. The "insights" are descriptive of this snapshot — they aren't claims about real-world retail behavior. A production version would benefit from: actual order-level data with timestamps, customer cohort tracking over time, and a control group for things like discount and subscription effects.
