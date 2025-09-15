from abc import ABC, abstractmethod
import model


class AbstractRepository(ABC):
    @abstractmethod
    def add(self, order: model.Order):
        raise NotImplementedError

    @abstractmethod
    def get(self, order: model.Order):
        raise NotImplementedError


class SqliteOrderRepository(AbstractRepository):
    def __init__(self, connection):
        self.conn = connection

    def add(self, order: model.Order) -> None:
        cursor = self.conn.cursor()

        # Check whether order already exists
        cursor.execute("""
            SELECT 1 FROM Orders WHERE order_id = ?
            """, (order.order_id,))  # Select at least 1 row to check order exists
        order_exists = cursor.fetchone() is not None

        # Handle insert into Orders table
        if not order_exists:
            basic_info = (order.order_id, order.weight,
                          order.cbm, order.store_id)

            cursor.execute(
                """
                INSERT INTO Orders (order_id, weight, cbm, store_id) VALUES
                                   (?, ?, ?, ?);
                """, basic_info)
        else:
            print(
                f"Order {order.order_id} already exists in Orders, skipping basic insert")

        cursor.execute("""
            DELETE FROM TripOrders WHERE order_id = ?
            """, (order.order_id,))

        for trip_id in order._assigned:
            cursor.execute("""
                INSERT INTO TripOrders (trip_id, order_id, assigned_weight, assigned_cbm)
                        VALUES (?, ?, ?, ?)
                """, (trip_id, order.order_id, order._assigned[trip_id]['weight'],
                      order._assigned[trip_id]['cbm']))

    def get(self, order_id: str) -> model.Order:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT *
            FROM Orders
            WHERE
                order_id = ?
            """, (order_id,))
        order = cursor.fetchone()

        if order is None:
            raise ValueError('OrderNotFound')
        else:
            result = model.Order(order[0], order[1], order[2], order[3])

        cursor.execute("""
            SELECT trip_id, assigned_weight, assigned_cbm
            FROM TripOrders
            WHERE
                order_id = ?
            """, (order_id,))
        order_state = cursor.fetchall()  # List[tuple()]

        # Use model logic to instantiate order state
        for assignment_row in order_state:
            result.assign_to(
                assignment_row[0], assignment_row[1], assignment_row[2])

        return result


class SqliteTripRepository(AbstractRepository):
    def __init__(self, connection):
        self.conn = connection

    def add(self, trip: model.Trip) -> None:
        cursor = self.conn.cursor()

        # Check whether trip already exists
        cursor.execute("""
            SELECT 1 FROM Trips WHERE trip_id = ?
            """, (trip.reference,))  # select one row
        trip_exists = cursor.fetchone() is not None

        # Handle insert into Trips table
        if not trip_exists:
            basic_info = (trip.reference,)

            cursor.execute("""
                INSERT INTO Trips (trip_id) VALUES
                                  (?);
                """, basic_info)
        else:
            print(
                f'Trip {trip.reference} already exists in Trips, skipping basic insert')

    def get(self, trip_id: str) -> model.Trip:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT trip_id
            FROM Trips
            WHERE trip_id = ?
            """, (trip_id,))
        trip = cursor.fetchone()
        # Invoke trip if exists
        if trip is None:
            raise ValueError('TripNotFound')
        else:
            result = model.Trip(trip_id)

        cursor.execute("""
            SELECT order_id, assigned_weight, assigned_cbm
            FROM TripOrders
            WHERE trip_id = ?
            """, (trip_id,))
        # Use model logic to instantiate trip state
        trip_state = cursor.fetchall()  # List[tuple()]

        for assignment_row in trip_state:
            result._orders[assignment_row[0]] = {
                'weight': assignment_row[1], 'cbm': assignment_row[2]}

        return result
