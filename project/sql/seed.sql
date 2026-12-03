INSERT INTO customers VALUES ('C1', 'Chiang Mai'), ('C2', 'Phuket'), ('C3', 'Bangkok')
ON CONFLICT DO NOTHING;

INSERT INTO products VALUES ('P1', 'Electronics'), ('P2', 'Stationery')
ON CONFLICT DO NOTHING;

INSERT INTO orders VALUES
    ('O1', 'C1', '2025-01-01T12:00:00Z', 'completed'),
    ('O2', 'C2', '2025-01-01T13:00:00Z', 'cancelled'),
    ('O3', 'C1', '2025-01-02T12:00:00Z', 'completed'),
    ('O4', 'C2', '2025-01-02T13:00:00Z', 'completed')
ON CONFLICT DO NOTHING;

INSERT INTO order_items VALUES
    ('O1', 1, 'P1', 2, 1250), ('O1', 2, 'P2', 1, 500), ('O2', 1, 'P1', 1, 1250),
    ('O3', 1, 'P2', 3, 500), ('O4', 1, 'P1', 1, 1250), ('O4', 2, 'P2', 1, 500)
ON CONFLICT DO NOTHING;

INSERT INTO calendar VALUES ('2025-01-01'), ('2025-01-02'), ('2025-01-03')
ON CONFLICT DO NOTHING;
