import pandas as pd
import sqlite3
import os


# Create SQLite database
conn = sqlite3.connect("transport_billing.db")
cursor = conn.cursor()

# Create table with schema
cursor.executescript("""
    DROP TABLE IF EXISTS Trips;
    DROP TABLE IF EXISTS Orders;
    DROP TABLE IF EXISTS TripOrders;

    CREATE TABLE Trips (
        trip_id TEXT PRIMARY KEY
        );

    CREATE TABLE Orders (
        order_id TEXT PRIMARY KEY,
        weight REAL,
        cbm REAL,
        store_id TEXT
        );

    CREATE TABLE TripOrders (
        trip_id TEXT,
        order_id TEXT,
        assigned_weight REAL,
        assigned_cbm REAL,
        PRIMARY KEY (trip_id, order_id),
        FOREIGN KEY (trip_id) REFERENCES Trips(trip_id),
        FOREIGN KEY (order_id) REFERENCES Orders(order_id)
        );
    """)

# Load CSV using Pandas and push to database
current_dir = os.path.dirname(os.path.abspath(__file__))
folder = os.path.join(current_dir, 'database')

pd.read_csv(os.path.join(folder, 'Trips.csv')).to_sql(
    'Trips', conn, if_exists="append", index=False)
pd.read_csv(os.path.join(folder, 'Orders.csv')).to_sql(
    'Orders', conn, if_exists="append", index=False)
pd.read_csv(os.path.join(folder, 'TripOrders.csv')).to_sql(
    'TripOrders', conn, if_exists="append", index=False)

# Test query using pandas
df = pd.read_sql("""
    SELECT t.trip_id, COUNT(t.Order_id) as order_count,
           SUM(o.weight) as trip_weight,
           SUM(o.cbm) as trip_cbm
    FROM TripOrders as t
    LEFT JOIN Orders as o ON t.order_id = o.order_id
    GROUP BY t.trip_id
""", conn)
print("Orders per Trip:\n", df)

# Test query using sqlite3

order_per_trip = cursor.execute(
    """
    SELECT t.trip_id, COUNT(t1.Order_id) as order_count
    FROM Trips as t
    LEFT JOIN TripOrders as t1 ON t.trip_id = t1.trip_id
    GROUP BY t.trip_id
    """)
print("Orders per Trip:\n", order_per_trip.fetchall())

conn.commit()
conn.close()
