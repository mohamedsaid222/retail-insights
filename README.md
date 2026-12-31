# Retail Insights — Online Retail II

End-to-end retail analytics with Python, SQL, Excel, Power BI, and an interactive static dashboard.

## Verified results
- Raw rows: 1,067,371; exact duplicates removed: 34,335.
- Gross sale lines: 1,003,214.
- Gross Sales: £19,642,692.15.
- Total product returns: £716,425.97.
- Allocated returns (inferred): £661,052.94; unallocated: £55,373.03.
- Estimated revenue after allocated returns: £18,981,639.21 (not confirmed net revenue).
- Gross RFM customers: 5,852; Champions contribute 68.73% of identified-customer gross revenue.
- Comparable 12-month Gross Sales growth: 2.52%; UK share: 85.53%.

Read METHODOLOGY_AND_FINDINGS.md before interpreting return-adjusted metrics.

## Run locally
```bash
pip install -r requirements.txt
python get_data.py
python clean_data.py
python export_sales.py
python build_excel.py
python build_dashboard.py
python run_sql.py
```
The main outputs are in data/processed. export_sales.py separately creates the one-million-row sales_gross.csv fact table for SQL/Power BI.

## Method
Gross Sales is the primary reporting basis. Returns are reported separately. Return-to-sale matching is inferred because the source has no explicit link. Monthly allocated returns use sale month; unallocated returns use return month. RFM membership uses tie-aware Recency and Frequency bands; Monetary is for reporting only.

## Tools
Python (Pandas, NumPy), SQLite/SQL, OpenPyXL, Power BI, HTML/CSS/JavaScript.

## Source
Chen, D. (2012). Online Retail II. UCI Machine Learning Repository: https://doi.org/10.24432/C5CG6D. The data download uses the allanvc/onlineretail2 GitHub mirror; review source terms before redistribution.
