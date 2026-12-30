import sqlite3
from pathlib import Path

def open_shop(period="All months"):
    db = sqlite3.connect(":memory:")
    schema = Path(__file__).with_name("shop.sql").read_text(encoding="utf-8-sig")
    db.executescript(schema)
    db.execute("""
        CREATE TEMP TABLE sales AS
        SELECT order_id, customer_id, month, product_id, product,
               quantity, price, quantity * price AS amount
        FROM orders JOIN order_items USING(order_id)
        JOIN products USING(product_id)
        WHERE status = 'Paid' AND (? = 'All months' OR month = ?)
    """, (period, period))
    db.execute("""
        CREATE TEMP VIEW receipts AS
        SELECT order_id, customer_id, month, SUM(amount) AS total
        FROM sales GROUP BY order_id, customer_id, month
    """)
    return db

queries = {
    "Products": """
WITH totals AS (
    SELECT product_id, product, SUM(quantity) AS units,
           SUM(amount) AS revenue
    FROM sales GROUP BY product_id, product
)
SELECT DENSE_RANK() OVER (ORDER BY revenue DESC) AS rank,
       product, units, revenue
FROM totals ORDER BY rank, product""",
    "Customers": """
SELECT name, COUNT(order_id) AS orders,
       COALESCE(SUM(total), 0) AS spent
FROM customers LEFT JOIN receipts USING(customer_id)
GROUP BY customer_id, name ORDER BY spent DESC, name""",
    "Above average": """
SELECT * FROM receipts
WHERE total > (SELECT AVG(total) FROM receipts)
ORDER BY total DESC, order_id""",
    "Order lines": """
SELECT order_id, month, product, quantity, price, amount
FROM sales ORDER BY order_id, product"""
}
