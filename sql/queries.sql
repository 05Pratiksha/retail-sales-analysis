-- Q1: Monthly revenue with month over month growth
WITH m AS (
  SELECT strftime('%Y-%m', order_date) AS month, ROUND(SUM(revenue), 0) AS revenue
  FROM orders GROUP BY 1
)
SELECT month, revenue,
       ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) * 100.0 / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m ORDER BY month;

-- Q2: Top 3 products in every category by revenue
SELECT category, product, revenue, rnk FROM (
  SELECT category, product, ROUND(SUM(revenue), 0) AS revenue,
         RANK() OVER (PARTITION BY category ORDER BY SUM(revenue) DESC) AS rnk
  FROM orders GROUP BY category, product
) WHERE rnk <= 3 ORDER BY category, rnk;

-- Q3: Top 10 customers by lifetime value
SELECT customer_id, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(revenue), 0) AS lifetime_value
FROM orders GROUP BY customer_id ORDER BY lifetime_value DESC LIMIT 10;

-- Q4: Does discounting actually lift basket size?
SELECT discount_pct, COUNT(*) AS orders, ROUND(AVG(quantity), 2) AS avg_qty, ROUND(AVG(revenue), 0) AS avg_order_value
FROM orders GROUP BY discount_pct ORDER BY discount_pct;

-- Q5: Payment method share and average delivery time
SELECT payment_method, COUNT(*) AS orders,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders), 1) AS share_pct,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM orders GROUP BY payment_method ORDER BY orders DESC
