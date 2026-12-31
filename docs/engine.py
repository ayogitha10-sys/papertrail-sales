import csv, io, json, sqlite3, re
from datetime import date

def load(text=None, allow_empty=False):
    global db, records
    lines = []
    d = sqlite3.connect(":memory:")
    schema = open("shop.sql").read()
    if text is None:
        d.executescript(schema)
        d.execute("""UPDATE orders SET month=CASE month WHEN 'Jan' THEN '2026-01'
                     WHEN 'Feb' THEN '2026-02' ELSE '2026-03' END""")
        d.execute("UPDATE order_items SET price=price*100")
        lines = list(d.execute("""
            SELECT order_id,name,month||'-01',product,quantity,price/100,status
            FROM orders JOIN order_items USING(order_id)
            JOIN customers USING(customer_id) JOIN products USING(product_id)
            ORDER BY order_id,product_id"""))
    else:
        d.executescript(schema.split("INSERT INTO")[0])
        reader = csv.reader(io.StringIO(text.lstrip("\ufeff")), strict=True)
        fields = [s.strip().lower().replace(" ","_") for s in next(reader,[])]
        required = "order_id customer date product quantity price".split()
        if not set(required)<=set(fields) or len(set(fields))!=len(fields):
            raise ValueError("Use unique headers including order_id, customer, date, product, quantity and price.")
        customers, products, orders, seen = {}, {}, {}, set()
        for n,row in enumerate(reader,2):
            if not row: continue
            if n>10001: raise ValueError("Limit the file to 10,000 lines of sales.")
            err = f"Row {n} - "
            if len(row)!=len(fields): raise ValueError(err+"check the number of columns.")
            r=dict(zip(fields,map(str.strip,row)))
            oid,name,day,item,qty,price=[r[k] for k in required]
            status=r.get("status","Paid").title()
            if not re.fullmatch("[1-9][0-9]{0,14}",oid): raise ValueError(err+"use a positive numeric order ID without leading zeros.")
            oid=int(oid)
            if not name or not item or max(len(name),len(item))>100 or any(x[0] in "=+-@" or not x.isprintable() for x in [name,item]):
                raise ValueError(err+"use plain customer and product names (1-100 characters).")
            try: assert date.fromisoformat(day).isoformat()==day
            except (ValueError,AssertionError): raise ValueError(err+"use a valid YYYY-MM-DD date.")
            if status not in ("Paid","Cancelled"): raise ValueError(err+"status must be Paid or Cancelled.")
            if not re.fullmatch("[1-9][0-9]{0,3}",qty) or not re.fullmatch(r"[0-9]{1,7}(?:\.[0-9]{1,2})?",price):
                raise ValueError(err+"quantity must be 1-9999 and price 0-9999999.99 with up to two decimals.")
            if oid in orders and orders[oid]!=(name,day,status): raise ValueError(err+"same order ID has different customer, date or status.")
            if (oid,item) in seen: raise ValueError(err+"duplicate product in one order. Combine quantities first.")
            lines.append((oid,name,day,item,int(qty),price,status))
            seen.add((oid,item))
            if name not in customers:
                customers[name]=len(customers)+1
                d.execute("INSERT INTO customers VALUES(?,?)",(customers[name],name))
            if item not in products:
                products[item]=len(products)+1
                d.execute("INSERT INTO products VALUES(?,?)",(products[item],item))
            if oid not in orders:
                orders[oid]=(name,day,status)
                d.execute("INSERT INTO orders VALUES(?,?,?,?)",(oid,customers[name],day[:7],status))
            d.execute("INSERT INTO order_items VALUES(?,?,?,?)",(oid,products[item],int(qty),round(float(price)*100)))
        if not orders and not allow_empty: raise ValueError("Add at least one sale below the header.")
        if d.execute("SELECT COALESCE(SUM(quantity*price),0) FROM order_items").fetchone()[0]>900000000000000:
            raise ValueError("Split this high-value file into smaller reports.")
    if 'db' in globals(): db.close()
    db, records = d, lines

def export_lines(lines):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow("order_id customer date product quantity price status".split())
    writer.writerows(lines)
    return output.getvalue()

def change(payload):
    # Reuse the CSV checks. Keep the original database until all rows pass.
    edit = json.loads(payload)
    lines = [] if edit["fresh"] else records.copy()
    index, row = edit["index"], edit["row"]
    if row is None:
        lines.pop(index)
    elif index < 0:
        lines.append(row)
    else:
        previous = lines[index]
        if str(previous[0]) == row[0]:
            for i, line in enumerate(lines):
                if line[0] == previous[0]:
                    lines[i] = (line[0],row[1],row[2],*line[3:6],row[6])
        lines[index] = row
    text = export_lines(lines)
    if len(text.encode()) > 2000000:
        raise ValueError("Limit sales to 2 MB so the saved CSV can be reopened.")
    load(text, allow_empty=True)


queries={
"Products":"""WITH totals AS (
 SELECT product, SUM(quantity) units, SUM(amount) revenue
 FROM sales GROUP BY product
)
SELECT DENSE_RANK() OVER (ORDER BY revenue DESC) AS rank,
       product, units, revenue
FROM totals ORDER BY rank, product""",
"Customers":"""SELECT name AS customer, COUNT(order_id) AS orders,
       COALESCE(SUM(total),0) AS spent
FROM customers LEFT JOIN receipts USING(customer_id)
GROUP BY customer_id ORDER BY spent DESC, name""",
"Above average":"""SELECT order_id, name AS customer, month, total
FROM receipts JOIN customers USING(customer_id)
WHERE total > (SELECT AVG(total) FROM receipts)
ORDER BY total DESC, order_id""",
"Order lines":"""SELECT order_id, month, product, quantity, price, amount
FROM sales ORDER BY order_id, product""",
"Monthly":"""SELECT month, COUNT(*) AS orders, SUM(total) AS revenue
FROM receipts GROUP BY month ORDER BY month"""}

def analyse(period,report):
    def rows(q): return db.execute(q).fetchall()
    db.executescript("DROP VIEW IF EXISTS receipts; DROP TABLE IF EXISTS sales;")
    db.execute("""CREATE TEMP TABLE sales AS
        SELECT order_id,customer_id,month,product,quantity,price,quantity*price AS amount
        FROM orders JOIN order_items USING(order_id) JOIN products USING(product_id)
        WHERE status='Paid' AND (?='' OR month=?)""",(period,period))
    db.execute("""CREATE TEMP VIEW receipts AS SELECT order_id,customer_id,month,SUM(amount) total
                 FROM sales GROUP BY order_id,customer_id,month""")
    q=queries[report]
    cur=db.execute(q)
    return json.dumps(dict(headers=[x[0] for x in cur.description],data=cur.fetchall(),sql=q,
        months=[m for m, in rows("SELECT DISTINCT month FROM orders ORDER BY month")],
        cancelled=db.execute("SELECT COUNT(*) FROM orders WHERE status='Cancelled' AND (?='' OR month=?)",(period,period)).fetchone()[0],
        metrics=rows("SELECT COALESCE(SUM(total),0),COUNT(*),COUNT(DISTINCT customer_id) FROM receipts")[0],
        products=rows(queries["Products"])))
load()
