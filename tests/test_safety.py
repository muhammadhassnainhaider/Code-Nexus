from conftest import add_booking, add_route, add_user, login, query


def accepted_ride(app):
    driver = add_user(app, "ahmed@ucp.edu.pk", driver_status="approved")
    rider = add_user(app, "sara@ucp.edu.pk")
    admin = add_user(app, "admin@ucp.edu.pk", role="admin")
    route = add_route(app, driver)
    booking = add_booking(app, route, rider, status="accepted")
    return driver, rider, admin, booking


def test_saf_01_sos_alerts_admins(client, app):
    driver, rider, admin, booking = accepted_ride(app)
    login(client, "sara@ucp.edu.pk")
    response = client.post("/api/sos", json={"booking_id": booking})
    assert response.status_code == 200
    assert response.get_json()["emergency_numbers"][0]["number"] == "1122"
    assert query(app, "SELECT message FROM notifications WHERE user_id = ?", (admin,)) is not None
    login(client, "admin@ucp.edu.pk")
    assert len(client.get("/api/admin/sos").get_json()) == 1


def test_saf_02_sos_refused(client, app):
    driver, rider, admin, booking = accepted_ride(app)
    with app.app_context():
        import database
        database.get_db().execute("UPDATE bookings SET status = 'pending' WHERE id = ?", (booking,))
        database.get_db().commit()
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/sos", json={"booking_id": booking}).status_code == 400
    assert client.post("/api/sos", json={"booking_id": 999}).status_code == 404
    add_user(app, "stranger@ucp.edu.pk")
    login(client, "stranger@ucp.edu.pk")
    assert client.post("/api/sos", json={"booking_id": booking}).status_code == 403


def test_saf_03_report_user(client, app):
    driver, rider, admin, booking = accepted_ride(app)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/reports", json={"user_id": driver, "reason": "Driving too fast"}).status_code == 201
    login(client, "admin@ucp.edu.pk")
    reports = client.get("/api/admin/reports").get_json()
    assert reports[0]["reported"] == "Ahmed"
    assert client.post(f"/api/admin/reports/{reports[0]['id']}/close").status_code == 200
    assert client.get("/api/admin/reports").get_json() == []
    assert client.post("/api/admin/reports/999/close").status_code == 404


def test_saf_04_report_refused(client, app):
    driver, rider, admin, booking = accepted_ride(app)
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/reports", json={"user_id": rider, "reason": "testing myself"}).status_code == 400
    assert client.post("/api/reports", json={"user_id": driver, "reason": "bad"}).status_code == 400
    assert client.post("/api/reports", json={"user_id": 999, "reason": "Driving too fast"}).status_code == 404
