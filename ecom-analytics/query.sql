SELECT
    c.name AS customer_name,
    p.name AS product_name,
    SUM(oi.quantity * p.price) AS total_spent
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id
JOIN order_items AS oi
  ON oi.order_id = o.order_id
JOIN products AS p
  ON p.product_id = oi.product_id
GROUP BY c.customer_id, p.product_id
ORDER BY c.name, total_spent DESC;

