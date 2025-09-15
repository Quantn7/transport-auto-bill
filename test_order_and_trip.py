import pytest
from model import Trip, Order


def make_trip_and_order(order_weight, order_cbm, store_id='999'):
    return (
        Order('ST001', order_weight, order_cbm, store_id),
        Trip('T001')
    )


def test_order_with_partial_assigned():
    order, trip = make_trip_and_order(200, 500)
    trip.assign(order, weight=150, cbm=360)

    assert 'T001' in order.trip_ids
    assert order.remaining_weight == 50
    assert order.remaining_cbm == 140


def test_order_assigned_to_two_trips():
    order, trip = make_trip_and_order(300, 600)
    trip.assign(order, weight=200, cbm=450)
    new_trip = Trip('T002')
    new_trip.assign(order, weight=100, cbm=150)

    # Check if two trips were assigned succesfully
    assert order.trip_ids == ['T001', 'T002']


def test_cannot_assign_if_remain_volume_smaller_than_required():
    order_big, trip = make_trip_and_order(200, 500)
    trip.assign(order_big, 120, 300)

    new_trip = Trip('T002')
    with pytest.raises(ValueError, match='Exceeds remaining'):
        new_trip.assign(order_big, weight=90, cbm=300)

    assert order_big.trip_ids == ['T001']  # Just one trip was assigned
    assert order_big.remaining_weight == 80
    assert order_big.remaining_cbm == 200


def test_cannot_assign_if_order_was_fully_assigned():
    order_big, trip = make_trip_and_order(200, 500)
    trip.assign(order_big)
    new_trip = Trip('T002')
    with pytest.raises(ValueError, match='Cannot assign, order was fully assigned'):
        new_trip.assign(order_big)

    assert order_big.trip_ids == ['T001']  # Just one trip was assigned


def test_assign_order_to_a_trip_increase_trip_weight_and_cbm():
    order, trip = make_trip_and_order(700, 1200)
    order_new = Order('ST002', 300, 750, '345')
    trip.assign(order)
    trip.assign(order_new)

    assert trip.trip_weight == 1000
    assert trip.trip_cbm == 1950


def test_discharge_order_from_a_trip_decrease_trip_weight_and_cbm():
    order, trip = make_trip_and_order(550, 1100)
    another_order = Order('ST005', 200, 540, '456')
    trip.assign(order, 400, 980)
    trip.assign(another_order)
    trip.discharge(another_order)

    assert trip.trip_weight == 400
    assert trip.trip_cbm == 980


def test_discharge_nonexist_order_raise_error():
    order, trip = make_trip_and_order(550, 1100)
    trip.assign(order)
    another_order = Order('ST005', 200, 540, '456')

    with pytest.raises(ValueError, match='Order was not assigned to trip'):
        trip.discharge(another_order)


def test_order_status_full_after_full_assign():
    order, trip = make_trip_and_order(500, 800)
    trip.assign(order)

    assert order.status == 'full'
    assert order.remaining_weight == 0
    assert order.remaining_cbm == 0


def test_order_status_partial_after_partial_assign():
    order, trip = make_trip_and_order(300, 800)
    trip.assign(order, weight=140, cbm=500)

    assert order.status == 'partial'
    assert order.remaining_weight == 160
    assert order.remaining_cbm == 300


def test_order_status_unassigned_initially():
    order, trip = make_trip_and_order(300, 500)

    assert order.status == 'unassigned'
    assert order.remaining_weight == 300
    assert order.remaining_cbm == 500


def test_order_negative_weight_raises_error():
    with pytest.raises(ValueError, match="non-negative"):
        Order("ST001", -200, 500, "999")


def test_assign_order_many_times_raises_error():
    order, trip = make_trip_and_order(300, 500)
    trip.assign(order)
    with pytest.raises(ValueError, match='Cannot assign, order was fully assigned'):
        trip.assign(order)


def test_reassign_overwrite_trip_volume():
    order, trip = make_trip_and_order(400, 700)
    trip.assign(order, 210, 520)
    trip.assign(order)

    assert trip.trip_weight == 190
    assert trip.trip_cbm == 180
