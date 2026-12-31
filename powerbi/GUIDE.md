# Power BI refresh guide
The included retail.pbix is a legacy snapshot. Load the revised CSVs and measures manually in Power BI Desktop; the Python pipeline does not edit the PBIX binary.

Generate data:
```bash
pip install -r requirements.txt
python get_data.py
python clean_data.py
python export_sales.py
```
Import sales_gross.csv, rfm_gross.csv, monthly_reconciliation.csv, country_gross.csv, product_gross.csv, returns_detail.csv, and return_allocations_inferred.csv. Set InvoiceDate to Date/Time, monetary fields to Decimal Number, and CustomerID to Whole Number.

Relate rfm_gross[CustomerID] (one) to sales_gross[CustomerID] (many). Do not join returns_detail[Invoice] to sales_gross[Invoice]: cancellation IDs are not the original sale invoice IDs. Allocations can span multiple sale lines. Use monthly_reconciliation for trends; allocated returns use sale month, unallocated returns use return month.

Use measures.dax. Gross Sales is the primary KPI. Label the adjusted figure “Estimated Revenue after Allocated Returns”; do not call it confirmed Net Revenue. Suggested pages: Overview, Customers, Returns. Keep monthly return date bases separate.
