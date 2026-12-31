-- Primary basis: Gross Sales. Tables: sales, returns, return_allocations_inferred, rfm_gross.
SELECT Month,ROUND(SUM(GrossSales),2) AS GrossSales,COUNT(DISTINCT Invoice) AS Invoices FROM sales GROUP BY Month ORDER BY Month;
WITH periods AS (SELECT CASE WHEN Month<'2010-12' THEN 'Dec09-Nov10' ELSE 'Dec10-Nov11' END AS Period,SUM(GrossSales) AS GrossSales FROM sales WHERE Month>='2009-12' AND Month<'2011-12' GROUP BY Period) SELECT Period,ROUND(GrossSales,2) AS GrossSales FROM periods;
SELECT Country,ROUND(SUM(GrossSales),2) AS GrossSales,ROUND(100.0*SUM(GrossSales)/(SELECT SUM(GrossSales) FROM sales),2) AS SharePct FROM sales GROUP BY Country ORDER BY GrossSales DESC;
SELECT StockCode,ROUND(SUM(GrossSales),2) AS GrossSales FROM sales GROUP BY StockCode ORDER BY GrossSales DESC LIMIT 20;
SELECT CustomerID,COUNT(DISTINCT Invoice) AS Invoices,ROUND(SUM(GrossSales),2) AS GrossSales,ROUND(SUM(GrossSales)/COUNT(DISTINCT Invoice),2) AS AverageInvoiceValue,MIN(InvoiceDate) AS FirstPurchase,MAX(InvoiceDate) AS LastPurchase FROM sales WHERE CustomerID IS NOT NULL GROUP BY CustomerID ORDER BY GrossSales DESC LIMIT 20;
SELECT Segment,COUNT(*) AS Customers,ROUND(SUM(Monetary),2) AS GrossSales,ROUND(100.0*SUM(Monetary)/(SELECT SUM(Monetary) FROM rfm_gross),2) AS RevenueSharePct FROM rfm_gross GROUP BY Segment ORDER BY GrossSales DESC;
SELECT ROUND(SUM(ReturnValue),2) AS TotalProductReturns,ROUND(SUM(AllocatedValue),2) AS AllocatedReturnsInferred,ROUND(SUM(UnallocatedValue),2) AS UnallocatedReturns FROM returns;
SELECT SaleMonth,ROUND(SUM(Value),2) AS AllocatedReturnsBySaleMonth FROM return_allocations_inferred GROUP BY SaleMonth ORDER BY SaleMonth;
SELECT strftime('%Y-%m',InvoiceDate) AS ReturnMonth,ROUND(SUM(UnallocatedValue),2) AS UnallocatedReturnsByReturnMonth FROM returns GROUP BY ReturnMonth ORDER BY ReturnMonth;
