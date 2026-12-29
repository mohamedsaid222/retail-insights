# Retail Insights: Online Retail II Analysis

Sales and customer analysis of a UK online retailer using Python, SQL and Excel, with an interactive web dashboard (`index.html`).

**Live dashboard:** https://mohamedsaid222.github.io/retail-insights/

## Business questions
1. How did revenue and invoice volume change over time?
2. Which countries and products contribute most?
3. How are identified customers split across RFM segments?

## Results
- 1,067,371 raw rows, 1,003,214 sales rows after cleaning.
- The United Kingdom is 85.5% of revenue.
- Revenue grew about 2.5% between Dec 2009-Nov 2010 and Dec 2010-Nov 2011.
- Champions bring 68.9% of identified-customer revenue.

## Run
    pip install -r requirements.txt
    python get_data.py
    python clean_data.py
    python run_sql.py
    python rfm.py
    python build_excel.py

## Cleaning assumptions
- Exact duplicate rows are removed.
- Only stock codes starting with five digits are kept.
- Cancellations (invoice starts with C) are excluded from sales, and sales need positive quantity and price.
- Revenue = Quantity x Price (GBP).

## Limitations
- No cost data, so this is revenue analysis, not profit.
- December 2011 is incomplete (ends on the 9th).
- 22.6% of sales rows have no CustomerID and are left out of RFM.

## Status
The Power BI report is planned; see `powerbi/`.

## Data
Chen, D. (2012). Online Retail II. UCI Machine Learning Repository, CC BY 4.0. https://doi.org/10.24432/C5CG6D
Downloaded via the allanvc/onlineretail2 GitHub mirror, which states non-commercial use.
