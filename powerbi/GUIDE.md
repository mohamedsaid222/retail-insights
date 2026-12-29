# Power BI dashboard
1. Run the Python scripts first, then Get data > Text/CSV: `data/sales_clean.csv` and `data/rfm.csv`.
2. In Power Query check types (InvoiceDate date/time, Revenue decimal, CustomerID whole number). Close & Apply.
3. Relate rfm[CustomerID] (one) to sales_clean[CustomerID] (many).
4. Measures:
```
Revenue = SUM(sales_clean[Revenue])
Orders = DISTINCTCOUNT(sales_clean[Invoice])
Customers = DISTINCTCOUNT(sales_clean[CustomerID])
Avg Order Value = DIVIDE([Revenue], [Orders])
```
5. Page 1: cards, revenue by Month (line), top 10 countries, top 10 products. Page 2: customers and revenue by Segment, slicer by Country.
6. Totals must match run_sql.py. Save the .pbix and a screenshot.
