
from conftest import add_booking, add_route, add_user, login, query, time_from_now


def setup_ride(app, seats=3, when=None):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    rider = add_user(app, "sara@ucp.edu.pk")
    route = add_route(app, driver, seats=seats, when=when)
    return driver, rider, route


def seats_left(app, route):
    return query(app, "SELECT seats_available FROM routes WHERE id = ?", (route,))["seats_available"]


def test_bkg_01_request_seat(client, app):
    driver, rider, route = setup_ride(app)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/bookings", json={"route_id": route, "seats": 1}).status_code == 201
    assert client.get("/api/bookings/mine").get_json()[0]["status"] == "pending"
    assert query(app, "SELECT message FROM notifications WHERE user_id = ?", (driver,)) is not None


def test_bkg_02_seat_boundaries(client, app):
    driver, rider, route = setup_ride(app, seats=3)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/bookings", json={"route_id": route, "seats": 0}).status_code == 400
    assert client.post("/api/bookings", json={"route_id": route, "seats": 4}).status_code == 400
    assert client.post("/api/bookings", json={"route_id": route, "seats": 3}).status_code == 201


def test_bkg_03_invalid_requests(client, app):
    driver, rider, route = setup_ride(app)
    login(client, "sara@ucp.edu.pk")
    client.post("/api/bookings", json={"route_id": route, "seats": 1})
    assert client.post("/api/bookings", json={"route_id": route, "seats": 1}).status_code == 409
    assert client.post("/api/bookings", json={"route_id": 999, "seats": 1}).status_code == 404
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/bookings", json={"route_id": route, "seats": 1}).status_code == 400


def test_bkg_04_ride_already_left(client, app):
    driver, rider, route = setup_ride(app, when=time_from_now(minutes=-1))
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/bookings", json={"route_id": route, "seats": 1}).status_code == 400


def test_bkg_05_driver_accepts(client, app):
    driver, rider, route = setup_ride(app)
    booking = add_booking(app, route, rider, seats=2)
    login(client, "ahmed@ucp.edu.pk")
    assert len(client.get(f"/api/routes/{route}/requests").get_json()) == 1
    assert client.post(f"/api/bookings/{booking}/accept").status_code == 200
    assert seats_left(app, route) == 1
    assert query(app, "SELECT message FROM notifications WHERE user_id = ?", (rider,)) is not None


def test_bkg_06_driver_declines(client, app):
    driver, rider, route = setup_ride(app)
    booking = add_booking(app, route, rider)
    login(client, "ahmed@ucp.edu.pk")
    assert client.post(f"/api/bookings/{booking}/decline").status_code == 200
    assert seats_left(app, route) == 3
    assert client.post(f"/api/bookings/{booking}/accept").status_code == 409


def test_bkg_07_last_seat_given_once(client, app):
    driver, rider, route = setup_ride(app, seats=1)
    other = add_user(app, "usman@ucp.edu.pk")
    first = add_booking(app, route, rider)
    second = add_booking(app, route, other)
    login(client, "ahmed@ucp.edu.pk")
    assert client.post(f"/api/bookings/{first}/accept").status_code == 200
    assert client.post(f"/api/bookings/{second}/accept").status_code == 409
    assert seats_left(app, route) == 0


def test_bkg_08_only_owner_answers(client, app):
    driver, rider, route = setup_ride(app)
    booking = add_booking(app, route, rider)
    login(client, "sara@ucp.edu.pk")
    assert client.post(f"/api/bookings/{booking}/accept").status_code == 403
    assert client.get(f"/api/routes/{route}/requests").status_code == 403
    assert client.get("/api/routes/999/requests").status_code == 404
    assert client.post("/api/bookings/999/accept").status_code == 404


def test_bkg_09_rider_cancels(client, app):
    driver, rider, route = setup_ride(app)
    booking = add_booking(app, route, rider, seats=2, status="accepted")
    with app.app_context():
        import database
        database.get_db().execute("UPDATE routes SET seats_available = 1 WHERE id = ?", (route,))
        database.get_db().commit()
    login(client, "sara@ucp.edu.pk")
    assert client.post(f"/api/bookings/{booking}/cancel").status_code == 200
    assert seats_left(app, route) == 3
    assert client.post(f"/api/bookings/{booking}/cancel").status_code == 409  # already cancelled


def test_bkg_10_cannot_cancel(client, app):
    driver, rider, route = setup_ride(app, when=time_from_now(minutes=-1))
    booking = add_booking(app, route, rider)
    login(client, "ahmed@ucp.edu.pk")
    assert client.post(f"/api/bookings/{booking}/cancel").status_code == 403
    login(client, "sara@ucp.edu.pk")
    assert client.post(f"/api/bookings/{booking}/cancel").status_code == 400
    assert client.post("/api/bookings/999/cancel").status_code == 404


def finished_ride(app):
    driver, rider, route = setup_ride(app, when=time_from_now(hours=-2))
    booking = add_booking(app, route, rider, status="accepted")
    return driver, rider, booking


def test_rat_01_rider_and_driver_rate(client, app):
    driver, rider, booking = finished_ride(app)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 5, "comment": "Great"}).status_code == 201
    login(client, "ahmed@ucp.edu.pk")
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 4}).status_code == 201
    assert query(app, "SELECT ratee_id FROM ratings WHERE rater_id = ?", (driver,))["ratee_id"] == rider


def test_rat_02_score_boundaries(client, app):
    driver, rider, booking = finished_ride(app)
    login(client, "sara@ucp.edu.pk")
    for bad in [0, 6, 4.5]:
        assert client.post("/api/ratings", json={"booking_id": booking, "score": bad}).status_code == 400
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 1}).status_code == 201


def test_rat_03_comment_length(client, app):
    driver, rider, booking = finished_ride(app)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 5, "comment": "a" * 301}).status_code == 400
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 5, "comment": "a" * 300}).status_code == 201


def test_rat_04_only_once(client, app):
    driver, rider, booking = finished_ride(app)
    login(client, "sara@ucp.edu.pk")
    client.post("/api/ratings", json={"booking_id": booking, "score": 5})
    assert client.post("/api/ratings", json={"booking_id": booking, "score": 3}).status_code == 409


def test_rat_05_not_before_ride_or_by_strangers(client, app):
    driver, rider, route = setup_ride(app)  # ride is tomorrow
    future = add_booking(app, route, rider, status="accepted")
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/ratings", json={"booking_id": future, "score": 5}).status_code == 400
    assert client.post("/api/ratings", json={"booking_id": 999, "score": 5}).status_code == 404
    add_user(app, "stranger@ucp.edu.pk")
    login(client, "stranger@ucp.edu.pk")
    assert client.post("/api/ratings", json={"booking_id": future, "score": 5}).status_code == 403


def test_rat_06_rating_shows_in_search(client, app):
    driver, rider, booking = finished_ride(app)
    login(client, "sara@ucp.edu.pk")
    client.post("/api/ratings", json={"booking_id": booking, "score": 4})
    add_route(app, driver)
    add_user(app, "usman@ucp.edu.pk")
    login(client, "usman@ucp.edu.pk")
    result = client.get("/api/search", query_string={"area": "DHA", "date": time_from_now(days=1)[:10]}).get_json()[0]
    assert result["driver_rating"] == 4.0
    assert result["rating_count"] == 1
