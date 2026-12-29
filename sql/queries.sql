-- 1. Revenue by month
SELECT Month, ROUND(SUM(Revenue)) revenue, COUNT(DISTINCT Invoice) orders FROM sales GROUP BY Month;
-- 2. Comparable 12-month periods (December 2011 is incomplete)
SELECT CASE WHEN Month<'2010-12' THEN 'Dec09-Nov10' ELSE 'Dec10-Nov11' END period, ROUND(SUM(Revenue)) revenue
FROM sales WHERE Month<'2011-12' GROUP BY period;
-- 3. Top 5 countries and their share
SELECT Country, ROUND(SUM(Revenue)) revenue, ROUND(100.0*SUM(Revenue)/(SELECT SUM(Revenue) FROM sales),1) share
FROM sales GROUP BY Country ORDER BY revenue DESC LIMIT 5;
-- 4. Top 5 products
SELECT StockCode, MAX(Description) product, ROUND(SUM(Revenue)) revenue FROM sales GROUP BY StockCode ORDER BY revenue DESC LIMIT 5;

-- 5. Customer Performance Analysis
SELECT
    CustomerID,
    COUNT(DISTINCT Invoice) AS Orders,
    ROUND(SUM(Revenue), 2) AS Customer_Revenue,
    ROUND(
        SUM(Revenue) * 1.0 /
        COUNT(DISTINCT Invoice), 2
    ) AS Average_Order_Value,
    MIN(InvoiceDate) AS First_Purchase,
    MAX(InvoiceDate) AS Last_Purchase
FROM sales
WHERE CustomerID IS NOT NULL
GROUP BY CustomerID
ORDER BY Customer_Revenue DESC
LIMIT 20;