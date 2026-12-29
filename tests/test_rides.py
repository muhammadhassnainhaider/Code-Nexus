
from conftest import add_booking, add_route, add_user, login, query, time_from_now

def ride(**changes):
    data = {"origin": "DHA Phase 5", "destination": "UCP Campus", "pickup_area": "DHA",
            "departure_time": time_from_now(days=1), "seats": 3, "price": 200}
    data.update(changes)
    return data


def test_rte_01_approved_driver_offers_ride(client, app):
    add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/routes", json=ride()).status_code == 201
    assert len(client.get("/api/routes/mine").get_json()) == 1


def test_rte_02_only_approved_drivers(client, app):
    add_user(app, "bilal@ucp.edu.pk", driver_status="pending")
    login(client, "bilal@ucp.edu.pk")
    assert client.post("/api/routes", json=ride()).status_code == 403


def test_rte_03_seat_boundaries(client, app):
    add_user(app, "ahmed@ucp.edu.pk", driver_status="approved", seats=4)
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/routes", json=ride(seats=0)).status_code == 400
    assert client.post("/api/routes", json=ride(seats=5)).status_code == 400
    assert client.post("/api/routes", json=ride(seats=1)).status_code == 201
    assert client.post("/api/routes", json=ride(seats=4)).status_code == 201


def test_rte_04_price_boundaries(client, app):
    add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/routes", json=ride(price=0)).status_code == 400
    assert client.post("/api/routes", json=ride(price=1001)).status_code == 400
    assert client.post("/api/routes", json=ride(price=1)).status_code == 201
    assert client.post("/api/routes", json=ride(price=1000)).status_code == 201


def test_rte_05_bad_time_area_or_places(client, app):
    add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/routes", json=ride(departure_time=time_from_now(minutes=-5))).status_code == 400
    assert client.post("/api/routes", json=ride(departure_time="tomorrow 8am")).status_code == 400
    assert client.post("/api/routes", json=ride(pickup_area="Mars")).status_code == 400
    assert client.post("/api/routes", json=ride(origin="")).status_code == 400


def test_rte_06_cancel_ride_tells_riders(client, app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    rider = add_user(app, "sara@ucp.edu.pk")
    route = add_route(app, driver)
    booking = add_booking(app, route, rider, status="accepted")
    login(client, "ahmed@ucp.edu.pk")
    assert client.post(f"/api/routes/{route}/cancel").status_code == 200
    assert query(app, "SELECT status FROM bookings WHERE id = ?", (booking,))["status"] == "cancelled"
    assert query(app, "SELECT message FROM notifications WHERE user_id = ?", (rider,)) is not None
    assert client.post(f"/api/routes/{route}/cancel").status_code == 409  # already cancelled


def test_rte_07_cannot_cancel_others_ride(client, app):
    ahmed = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    add_user(app, "fatima@ucp.edu.pk", driver_status="approved")
    route = add_route(app, ahmed)
    login(client, "fatima@ucp.edu.pk")
    assert client.post(f"/api/routes/{route}/cancel").status_code == 403
    assert client.post("/api/routes/999/cancel").status_code == 404


def search(client, **changes):
    params = {"area": "DHA", "date": time_from_now(days=1)[:10], "from": "00:00", "to": "23:59", "seats": "1"}
    params.update(changes)
    return client.get("/api/search", query_string=params)


def test_src_01_finds_matching_ride_with_rating(client, app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    add_user(app, "sara@ucp.edu.pk")
    add_route(app, driver)
    login(client, "sara@ucp.edu.pk")
    results = search(client).get_json()
    assert len(results) == 1
    assert results[0]["driver_name"] == "Ahmed"
    assert results[0]["make"] == "Toyota"
    assert results[0]["rating_count"] == 0


def test_src_02_time_window_edges(client, app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    add_user(app, "sara@ucp.edu.pk")
    day = time_from_now(days=1)[:10]
    add_route(app, driver, when=f"{day} 08:00")
    login(client, "sara@ucp.edu.pk")
    assert len(search(client, **{"from": "08:00", "to": "09:00"}).get_json()) == 1
    assert len(search(client, **{"from": "07:00", "to": "08:00"}).get_json()) == 1
    assert len(search(client, **{"from": "08:01", "to": "09:00"}).get_json()) == 0


def test_src_03_wrong_area_or_not_enough_seats(client, app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    add_user(app, "sara@ucp.edu.pk")
    add_route(app, driver, seats=2)
    login(client, "sara@ucp.edu.pk")
    assert search(client, area="Gulberg").get_json() == []
    assert len(search(client, seats="2").get_json()) == 1
    assert search(client, seats="3").get_json() == []


def test_src_04_invalid_search(client, app):
    add_user(app, "sara@ucp.edu.pk")
    login(client, "sara@ucp.edu.pk")
    assert search(client, area="Mars").status_code == 400
    assert search(client, date="").status_code == 400
    assert search(client, **{"from": "09:00", "to": "09:00"}).status_code == 400
    assert search(client, seats="0").status_code == 400
    assert search(client, seats="abc").status_code == 400


def test_src_05_hides_own_cancelled_and_past_rides(client, app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    add_user(app, "sara@ucp.edu.pk")
    route = add_route(app, driver)
    login(client, "ahmed@ucp.edu.pk")
    assert search(client).get_json() == []
    client.post(f"/api/routes/{route}/cancel")
    login(client, "sara@ucp.edu.pk")
    assert search(client).get_json() == []


def test_src_06_areas_list(client):
    assert "DHA" in client.get("/api/areas").get_json()
