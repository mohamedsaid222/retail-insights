# Retail Insights: Online Retail II Analysis

An end-to-end sales and customer analytics project using Python, SQL, Excel, and Power BI, supported by an interactive web dashboard.

**Live Dashboard:** [View Interactive Dashboard](https://mohamedsaid222.github.io/retail-insights/)

**GitHub Repository:** [View Source Code](https://github.com/mohamedsaid222/retail-insights)

## Business Questions

1. How did revenue and invoice volume change over time?
2. Which countries and products contribute most to total revenue?
3. How are identified customers distributed across customer segments?
4. Which customers generate the highest revenue, and how frequently do they purchase?

## Key Results

- Processed 1,067,371 raw rows into 1,003,214 sales records after cleaning.
- The United Kingdom accounts for 85.5% of total revenue.
- Revenue increased by approximately 2.5% between the comparable periods Dec 2009–Nov 2010 and Dec 2010–Nov 2011.
- Identified customers generated £17.07M in revenue, representing 86.9% of total revenue.
- Champions account for 68.9% of identified-customer revenue.
- Analyzed 5,852 identified customers using customer segmentation and purchasing behavior.

## Tools & Technologies

- **Python:** Data cleaning, transformation, and RFM analysis (Pandas).
- **SQL:** Business analysis and customer performance queries (SQLite).
- **Excel:** Summary reporting and charts (OpenPyXL).
- **Power BI:** Interactive reporting and visualization.
- **HTML, CSS & JavaScript:** Interactive web dashboard.

## Project Workflow

1. **Data Extraction:** Downloaded the Online Retail II dataset.
2. **Data Cleaning:** Removed duplicates, excluded cancellations, and filtered invalid sales records.
3. **Exploratory & Business Analysis:** Analyzed revenue trends, countries, products, and customer performance using SQL.
4. **Customer Segmentation:** Calculated Recency, Frequency, and Monetary metrics to analyze customer behavior.
5. **Reporting & Visualization:** Created Excel and Power BI reports, along with an interactive web dashboard.


## Power BI Dashboard

Three pages (Overview, Countries, Customers). Report file: [retail.pbix](powerbi/retail.pbix)

![Power BI dashboard](powerbi/overview.PNG)

## Run Locally

```bash
pip install -r requirements.txt

python get_data.py
python clean_data.py
python run_sql.py
python rfm.py
python build_excel.py
```

## Cleaning Assumptions

- Exact duplicate rows are removed.
- Only stock codes starting with five digits are retained.
- Cancellations (invoices starting with `C`) are excluded.
- Sales records must have positive quantities and prices.
- Revenue is calculated as `Quantity × Price` (GBP).

## Limitations & Considerations

- **Revenue vs. Profit:** The dataset does not include product costs or operating expenses. Therefore, this project analyzes revenue, not gross or net profit.
- **Incomplete Period:** December 2011 is incomplete, with data ending on December 9. It is excluded from the comparable 12-month revenue growth analysis.
- **Missing Customer IDs:** 22.6% of sales records have no CustomerID. These records account for approximately £2.57M (13.1%) of total revenue and are excluded from customer segmentation.
- **RFM Segmentation:** Customer segments are assigned using Recency and Frequency scores. Monetary value is used to evaluate the revenue contribution of each segment rather than determine segment membership.

## Project Status

Completed: Python analysis pipeline, SQL queries, Excel reporting, Power BI report, and interactive web dashboard.

## Data Source

Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. [https://doi.org/10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D).

The dataset was downloaded through the [allanvc/onlineretail2 GitHub mirror](https://github.com/allanvc/onlineretail2). Refer to the original dataset terms and the mirror's stated usage restrictions when redistributing the data.
