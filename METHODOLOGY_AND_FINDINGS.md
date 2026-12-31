# Retail Insights — methodology and verified results

## Reporting policy
Gross Sales is the primary basis for monthly trends, countries, products, invoices, customer revenue, and RFM segmentation. Returns are separate:
- Total Product Returns.
- Allocated Returns (Inferred): matched to earlier sales using rules; not confirmed.
- Unallocated Returns.
- Revenue after Allocated Returns (Estimated): Gross Sales less inferred allocations; not confirmed net revenue.

## Cleaning
Online Retail II has 1,067,371 raw rows. Exact duplicate rows are removed across the raw dataset (34,335 rows). This is a cleaning assumption, not proof of why duplicates exist. Product StockCodes must begin with five digits; postage, fees, discounts, and manual lines are excluded. Gross sale lines require a non-cancellation invoice, positive quantity/price, and valid date. The gross fact table contains 1,003,214 sale lines.

## Inferred return matching
The source has no explicit key linking a cancellation to its original sale. Matching requires same CustomerID, normalized StockCode, unit price (integer pence), and a strictly earlier sale timestamp. Cancellations are processed chronologically; each is completed before the next. The most recent eligible sale is consumed first (LIFO), with source-row order as a stable tie-break. Allocated quantity cannot exceed remaining sold quantity. Every link is marked inferred.

| Metric | GBP |
|---|---:|
| Gross Sales | £19,642,692.15 |
| Total Product Returns | £716,425.97 |
| Allocated Returns (Inferred) | £661,052.94 |
| Unallocated Returns | £55,373.03 |
| Revenue after Allocated Returns (Estimated) | £18,981,639.21 |

Allocated plus unallocated returns reconcile to total returns. Gross less allocated returns reconciles to estimated revenue. Allocated returns are attributed to sale month; unallocated returns to actual return month. These columns use different date bases and must remain separate.

## RFM
RFM uses identified customers only. Recency and Frequency determine segments; Monetary is for revenue reporting only. Tie-aware, dataset-derived bands:
- Recency: 0–19 days = 5; 20–59 = 4; 60–187 = 3; 188–409 = 2; over 409 = 1.
- Frequency: 9+ invoices = 5; 5–8 = 4; 3–4 = 3; 2 = 2; 1 = 1.
Equal raw values receive equal scores. Champions have R≥4 and F≥4 (purchase within 59 days and at least five distinct invoices). Gross RFM has 5,852 customers; Champions: 1,402 and 68.73% of identified-customer gross revenue. Estimated RFM is a separate sensitivity view with 5,839 customers.

## Verified results and limitations
Comparable Gross Sales growth Dec 2009–Nov 2010 to Dec 2010–Nov 2011: 2.52%. UK share: 85.53%. 25 months, 43 countries, and 4,877 products reconcile against independent validation outputs. The indexed implementation reproduces all 15,576 allocation links, sale invoices, products, quantities, and values. 57 match-class labels are reclassified from “exact, one candidate” to “partial, one candidate” under the stricter exact definition; allocation rows and values are unchanged.

No cost/expense data is available, so this is revenue analysis, not profit analysis. December 2011 is incomplete and excluded from comparable growth. Customer analysis excludes missing CustomerID. RFM thresholds are dataset-specific.
