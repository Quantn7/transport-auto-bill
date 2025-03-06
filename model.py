from typing import *
from dataclasses import dataclass
from enum import Enum, auto

def assign(order, trip):
    pass

@dataclass(frozen=True)
class Destination:
    region: str = ""
    province: str = ""
    district: str = ""
    distance: float = 0.0 # distance in km

class OrderStatus(Enum):
    PLACED = "PLACED"
    PARTIAL_ASSIGNED = "PARTIAL_ASSIGNED"
    ASSIGNED = "ASSIGNED"

print(OrderStatus.PLACED)

class Order:
    def __init__(self, order_id: str, order_weight: float, order_cbm: float, storeid: str, storename: str,
                 status: OrderStatus = OrderStatus.PLACED):
        self.order_id = order_id
        self.order_weight = order_weight
        self.order_cbm = order_cbm
        self.storeid = storeid
        self.storename = storename
        self.status = status
        self.destination = Destination()

    def __str__(self):
        print(f"Order {self.order_id} has {self.order_weight} tons and {self.order_cbm} cbm")

class Trip:
    def __init__(self, ref: str):
        self.reference = ref
        self._assignment = set()

    def __str__(self):
        print(f"Trip {self.reference} with {self.trip_weight} tons and {self.trip_cbm} cbm")

    def __eq__(self, other):
        if not isinstance(other, Trip):
            return False
        return other.reference == self.reference

    def __hash__(self):
        return hash(self.reference)

    def assign(self, order: Order):
        self._assignment.add(order)

    def discharge(self, order: Order):
        self._assignment.remove(order)

    @property
    def trip_weight(self):
        return sum(order.order_weight for order in self._assignment)

    @property
    def trip_cbm(self):
        return sum(order.order_cbm for order in self._assignment)

class Truck:
    def __init__(self, truckid, max_weight, max_cbm):
        self.truckid = truckid
        self.max_weight = max_weight
        self.max_cbm = max_cbm
	




