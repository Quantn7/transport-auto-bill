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

    cursor.executescript("""
        INSERT INTO Orders (order_id, weight, cbm, store_id) VALUES
                           ('ST-001', 200, 500, '159'),
                           ('ST-002', 350, 700, '159'),
                           ('ST-004', 3.4, 0.8, '170');

        INSERT INTO TripOrders (trip_id, order_id, assigned_weight, assigned_cbm) VALUES
                               ('T-001', 'ST-001', 200, 500),
                               ('T-001', 'ST-002', 250, 600);

        INSERT INTO Trips (trip_id) VALUES
                          ('T-001'),
                          ('T-002'),
                          ('T-003')
        """)

    conn.commit()

    yield conn

    # --- TEARDOWN ---
    conn.close()


def test_repository_can_get_order_with_assignment(in_memory_db):

    order_repo = repository.SqliteOrderRepository(in_memory_db)
    order = order_repo.get('ST-002')

    expect = model.Order('ST-002', 350, 700, '159')

    assert order == expect  # Order.__eq__ only compares order_id
    assert order._assigned == {'T-001': {'weight': 250, 'cbm': 600}}
    assert order.trip_ids == ['T-001']


def test_repository_can_add_order(in_memory_db):
    order_repo = repository.SqliteOrderRepository(in_memory_db)
    test_order = model.Order('ST-003', 3.4, 0.6, '160')
    order_info = (test_order.order_id, test_order.weight,
                  test_order.cbm, test_order.store_id)

    order_repo.add(test_order)
    in_memory_db.commit()

    # SQL command to get order information
    cursor = in_memory_db.cursor()
    cursor.execute("""
        SELECT *
        FROM Orders
        WHERE order_id = 'ST-003'
        """)
    rows = cursor.fetchone()

    cursor.execute("""
        SELECT 1
        FROM TripOrders
        WHERE order_id = 'ST-003'
        """)
    triporder_exists = cursor.fetchone() is not None

    assert rows == order_info
    assert triporder_exists is False


def test_repository_can_save_order_with_assignment(in_memory_db):
    order_repo = repository.SqliteOrderRepository(in_memory_db)
    test_order = model.Order('ST-003', 3.5, 0.8, '161')
    test_trip = model.Trip('T-004')

    # Assign order to trip
    test_order.assign_to(test_trip.reference)

    order_repo.add(test_order)
    in_memory_db.commit()

    cursor = in_memory_db.cursor()
    cursor.execute("""
        SELECT assigned_weight, assigned_cbm
        FROM TripOrders
        WHERE order_id = 'ST-003'
        """)
    assignment_rows = cursor.fetchone()

    assert test_order._assigned['T-004']['weight'] == assignment_rows[0]
    assert test_order._assigned['T-004']['cbm'] == assignment_rows[1]
    assert test_order.trip_ids[0] == 'T-004'


def test_repository_can_get_order_without_assignment(in_memory_db):
    order_repo = repository.SqliteOrderRepository(in_memory_db)

    o1 = order_repo.get('ST-004')

    assert o1._assigned == {} and o1.trip_ids == []
    assert o1.status == 'unassigned'


def test_repository_raise_error_when_get_non_exist_order(in_memory_db):
    order_repo = repository.SqliteOrderRepository(in_memory_db)
    with pytest.raises(ValueError, match="OrderNotFound"):
        order_repo.get('ST-010')


def test_repository_can_save_order_with_multi_assignment(in_memory_db):
    order = model.Order('ST-012', 5.4, 1.5, '320')
    trip1 = model.Trip('T-020')
    trip2 = model.Trip('T-021')

    trip1.assign(order, 3.0, 1.1)
    trip2.assign(order)

    order_repo = repository.SqliteOrderRepository(in_memory_db)
    order_repo.add(order)

    cursor = in_memory_db.cursor()
    cursor.execute("""
        SELECT *
        FROM TripOrders
        WHERE order_id = 'ST-012'
        """)
    rows = cursor.fetchall()

    assert len(rows) == 2
    assert rows[0][2] == 3.0
    assert round(rows[1][2], 1) == 2.4


def test_repository_can_save_order_after_change_state(in_memory_db):
    order_repo = repository.SqliteOrderRepository(in_memory_db)
    order = order_repo.get('ST-001')
    order.discharge_from('T-001')
    order_repo.add(order)

    cursor = in_memory_db.cursor()
    cursor.execute("""
        SELECT 1
        FROM TripOrders
        WHERE order_id = 'ST-001'
        """)

    assert cursor.fetchone() is None


def test_repository_can_add_trip(in_memory_db):
    trip_repo = repository.SqliteTripRepository(in_memory_db)
    trip1 = model.Trip('T-011')
    trip_repo.add(trip1)
    cursor = in_memory_db.cursor()
    cursor.execute("""
        SELECT 1
        FROM Trips
        WHERE trip_id = 'T-011'
        """)

    assert cursor.fetchone() is not None


def test_repository_can_get_empty_trip(in_memory_db):
    trip_repo = repository.SqliteTripRepository(in_memory_db)
    trip = trip_repo.get('T-003')

    assert trip._orders == {}



def test_repository_can_get_trip_with_assigment(in_memory_db):
    trip_repo = repository.SqliteTripRepository(in_memory_db)
    trip = trip_repo.get('T-001')

    assert trip._orders == {'ST-001': {'weight': 200, 'cbm': 500},
                            'ST-002': {'weight': 250, 'cbm': 600}}


def test_repository_raise_error_when_get_non_exist_trip(in_memory_db):
    trip_repo = repository.SqliteTripRepository(in_memory_db)
    with pytest.raises(ValueError, match='TripNotFound'):
        trip_repo.get('T-005')
