PRAGMA foreign_keys = ON;
CREATE TABLE customers(
    customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL
);
CREATE TABLE products(
    product_id INTEGER PRIMARY KEY, product TEXT NOT NULL
);
CREATE TABLE orders(
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers,
    month TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Paid','Cancelled'))
);
CREATE TABLE order_items(
    order_id INTEGER REFERENCES orders NOT NULL,
    product_id INTEGER REFERENCES products NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    price INTEGER NOT NULL CHECK(price >= 0),
    PRIMARY KEY(order_id, product_id)
);
INSERT INTO customers VALUES
(1,'Mira'),(2,'Dev'),(3,'Isha'),(4,'Ravi'),(5,'Leela');
INSERT INTO products VALUES
(1,'Notebook'),(2,'Pen set'),(3,'Desk lamp'),(4,'Canvas bag'),(5,'Planner');
INSERT INTO orders VALUES
(101,1,'Jan','Paid'),(102,2,'Jan','Paid'),(103,3,'Jan','Cancelled'),
(104,1,'Feb','Paid'),(105,3,'Feb','Paid'),(106,4,'Feb','Paid'),
(107,2,'Mar','Paid'),(108,4,'Mar','Paid'),(109,1,'Mar','Paid');
INSERT INTO order_items VALUES
(101,1,2,150),(101,2,1,100),(102,3,1,600),(103,3,4,600),
(104,4,2,350),(105,5,2,250),(106,1,3,150),(106,2,2,100),
(107,3,2,600),(108,5,3,250),(109,4,1,350),(109,1,1,150);
