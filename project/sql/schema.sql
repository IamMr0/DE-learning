CREATE TABLE IF NOT EXISTS customers (
    customer_id text PRIMARY KEY,
    city text NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    product_id text PRIMARY KEY,
    category text NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id text PRIMARY KEY,
    customer_id text NOT NULL REFERENCES customers(customer_id),
    ordered_at text NOT NULL,
    status text NOT NULL CHECK (status IN ('completed', 'cancelled'))
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id text NOT NULL REFERENCES orders(order_id),
    line_number integer NOT NULL CHECK (line_number > 0),
    product_id text NOT NULL REFERENCES products(product_id),
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price_cents integer NOT NULL CHECK (unit_price_cents >= 0),
    PRIMARY KEY (order_id, line_number)
);

CREATE TABLE IF NOT EXISTS calendar (date text PRIMARY KEY);
CREATE INDEX IF NOT EXISTS orders_customer_time ON orders(customer_id, ordered_at);
