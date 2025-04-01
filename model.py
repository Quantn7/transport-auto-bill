from typing import *
from dataclasses import dataclass

@dataclass(frozen=True)
class Destination:
    region: str = ""
    province: str = ""
    district: str = ""
    distance: float = 0.0 # distance in km

class Order:
    def __init__(self, order_id: str, weight: float, cbm: float,
                 store_id: str, store_name: str):
        if weight < 0 or cbm < 0:
            raise ValueError('non-negative')
        self.order_id = order_id
        self.weight = weight
        self.cbm = cbm
        self.store_id = store_id
        self.store_name = store_name
        self.trip_ids: List[str] = []
        self._assigned: Dict[str, dict] = {} #{trip_id: {'weight': float, 'cbm': float}}

    @property
    def remaining_weight(self):
        return self.weight - sum(part['weight'] for part in self._assigned.values())

    @property
    def remaining_cbm(self):
        return self.cbm - sum(part['cbm'] for part in self._assigned.values())

    @property
    def status(self):
        if self.remaining_weight == self.weight and self.remaining_cbm == self.cbm:
            return 'unassigned'
        elif self.remaining_weight > 0 and self.remaining_cbm > 0:
            return 'partial'
        else:
            return 'full'

    def assign_to(self, trip_id: str, weight: float = None, cbm: float = None) -> None:
        w = weight if weight is not None else self.remaining_weight
        c = cbm if cbm is not None else self.remaining_cbm
        if w > self.remaining_weight or c > self.remaining_cbm:
            raise ValueError(f"exceeds remaining")
        self._assigned[trip_id] = {'weight': w, 'cbm': c}
        if trip_id not in self.trip_ids:
            self.trip_ids.append(trip_id)

    def discharge_from(self, trip_id: str) -> None:
        if trip_id not in self._assigned:
            raise ValueError('order was not assigned to trip')
        self._assigned.pop(trip_id)
        self.trip_ids.remove(trip_id)

class Trip:
    def __init__(self, ref: str):
        self.reference = ref
        self._orders = dict() # ({Order: {'weight': float, 'cbm': float }})

    def __str__(self):
        print(f"Trip {self.reference} with {self.trip_weight} tons and {self.trip_cbm} cbm")

    def __eq__(self, other):
        if not isinstance(other, Trip):
            return False
        return other.reference == self.reference

    def __hash__(self):
        return hash(self.reference)

    def can_assign(self, order: Order, weight: float = None, cbm: float = None) -> bool:
        w = weight if weight is not None else order.remaining_weight
        c = cbm if cbm is not None else order.remaining_cbm
        return (w <= order.remaining_weight and c <= order.remaining_cbm)

    def assign(self, order: Order, weight: float = None, cbm: float = None):
        if order in self._orders:
            raise ValueError('multiple assign')
        elif order.status == 'full':
            raise ValueError('cannot assign, order was fully assigned')
        w = weight if weight is not None else order.remaining_weight
        c = cbm if cbm is not None else order.remaining_cbm
        if not self.can_assign(order, w, c):
            raise ValueError('exceeds remaining')
        order.assign_to(self.reference, w, c)
        self._orders[order] = {'weight': w, 'cbm': c}

    def discharge(self, order: Order):
        if order not in self._orders:
            raise ValueError('order was not assigned to trip')
        order.discharge_from(self.reference)
        self._orders.pop(order)

    @property
    def trip_weight(self):
        return sum(order.weight for order in self._orders)

    @property
    def trip_cbm(self):
        return sum(order.cbm for order in self._orders)

class Truck:
    def __init__(self, truckid, max_weight, max_cbm):
        self.truckid = truckid
        self.max_weight = max_weight
        self.max_cbm = max_cbm
	




