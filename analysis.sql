use sales_project;

/* --------- Over All Performance--------- */

SELECT ROUND(SUM(sales_price),2) AS total_sales,
       ROUND(SUM(profit),2) AS total_profit,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(profit)/SUM(sales_price)*100,2) AS margin_pct
FROM sales;

/* --------- yearly Trend --------- */

SELECT YEAR(order_date) AS yr,
       ROUND(SUM(sales_price),2) AS total_sales,
       ROUND(SUM(profit),2) AS total_profit
FROM sales
GROUP BY YEAR(order_date)
ORDER BY yr;

/* --------- Loss MAking Subcategories --------- */

SELECT sub_category, ROUND(SUM(profit),2) AS total_profit
FROM sales
GROUP BY sub_category
HAVING SUM(profit) < 0
ORDER BY total_profit;

SELECT sub_category,
       ROUND(AVG(discount)*100,1) AS avg_discount_pct,
       ROUND(SUM(sales_price),2) AS total_sales,
       ROUND(SUM(profit),2) AS total_profit
FROM sales
WHERE sub_category IN ('Tables','Bookcases','Supplies')
GROUP BY sub_category;

/* --------- Top 10 Products BY Sales --------- */

SELECT product_name, ROUND(SUM(sales_price),2) AS total_sales
FROM sales
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 10;

/* --------- Effect of Discounts On Sales --------- */

SELECT discount, COUNT(*) AS line_items,
       ROUND(SUM(profit),2) AS total_profit
FROM sales
GROUP BY discount
ORDER BY discount;



-- Loss-making states-------
SELECT state, ROUND(SUM(profit),2) AS total_profit
FROM sales
GROUP BY state
HAVING SUM(profit) < 0
ORDER BY total_profit;



GROUP BY discount
ORDER BY discount;

