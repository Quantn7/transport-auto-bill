import pytest
import sqlite3
import model
import repository

@pytest.fixture(scope='function')
def in_memory_db():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()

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
    conn.commit()

    yield conn

    # --- TEARDOWN ---
    conn.close()

def test_repository_can_add_order(in_memory_db):
    conn = in_memory_db
    cursor = conn.cursor()

    order_repo = repository.SqliteOrderRepository(conn)
    order = model.Order('ST-001', 15, 40, '159')
    order_repo.add(order)

    query_order = cursor.execute(
        """
        SELECT *
        FROM Orders
        WHERE order_id = 'ST-001'
        """)

    expect = ['ST-001', 15.0, 40.0, '159']

    assert list(query_order.fetchone()) == expect

def test_repository_can_get_order():
    pass
    

def test_repository_can_retrieve_trip_with_orders():
    pass







