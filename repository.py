from abc import ABC, abstractmethod
import model
import sqlite3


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

    def add(self, order: model.Order):
        t = (order.order_id, order.weight, order.cbm, order.store_id)
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO Orders (order_id, weight, cbm, store_id) VALUES
                               (?, ?, ?, ?)
            """, t)

    def get(self, orderid: str) -> model.Order:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT *
            FROM Orders
            WHERE
                order_id = ?
            """, (orderid,))
        order = cursor.fetchone()
        conn.close()
        return model.Order(order[0], order[1], order[2], order[3])

    def list(self):
        return self.session.query(model.Order).all()
