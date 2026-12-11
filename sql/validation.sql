-- Read-only validation queries for the Fabric SQL analytics endpoint.
-- Reconstructed from project logic; run after SQL endpoint synchronization.
SELECT source_file, COUNT(*) AS raw_records
FROM bronze.incremental_sales GROUP BY source_file ORDER BY source_file;

SELECT metric, total FROM gold.data_quality_summary ORDER BY metric;

SELECT COUNT(*) AS silver_records, COUNT(DISTINCT order_id) AS unique_orders
FROM silver.incremental_sales;

SELECT order_id, COUNT(*) AS occurrences FROM silver.incremental_sales
GROUP BY order_id HAVING COUNT(*) > 1;

SELECT order_id, source_file, quantity, updated_at, net_sales
FROM silver.incremental_sales WHERE order_id IN ('000001','O00001');

SELECT COUNT(*) AS malformed_order_rejected FROM silver.rejected_sales
WHERE order_id = '000001' AND source_file = 'sales_day_04.csv';

SELECT payment_status, COUNT(*) AS total_orders, SUM(gross_sales) AS gross_sales,
       SUM(discount_value) AS total_discount, SUM(net_sales) AS net_sales
FROM silver.incremental_sales GROUP BY payment_status;

SELECT SUM(gross_sales) AS gross_sales, SUM(discount_value) AS total_discount,
       SUM(net_sales) AS net_sales,
       ROUND(SUM(gross_sales)-SUM(discount_value)-SUM(net_sales),2) AS reconciliation_difference
FROM silver.incremental_sales;

SELECT ROUND((SELECT SUM(net_sales) FROM silver.incremental_sales) -
             (SELECT SUM(net_revenue) FROM gold.revenue_by_status),2) AS status_difference,
       ROUND((SELECT SUM(net_sales) FROM silver.incremental_sales) -
             (SELECT SUM(net_revenue) FROM gold.daily_revenue),2) AS daily_difference;

SELECT * FROM gold.ingestion_control ORDER BY source_file;
