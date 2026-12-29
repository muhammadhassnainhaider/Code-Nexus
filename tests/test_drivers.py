"""Tests for becoming a driver and the admin dashboard (FR4, FR5, FR20). Owner: Ismail.
Techniques: equivalence partitioning and boundary values (seats 0 / 1 / 7 / 8)."""
from conftest import add_user, login, query

CAR = {"licence_number": "LHR-123", "make": "Suzuki", "model": "Cultus", "colour": "Silver", "plate": "leb-4321", "seats": 4}


def test_drv_01_apply_valid(client, app):
    add_user(app, "sara@ucp.edu.pk")
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/driver/apply", json=CAR).status_code == 201
    assert client.get("/api/me").get_json()["driver_status"] == "pending"
    assert client.get("/api/driver/vehicle").get_json()["plate"] == "LEB-4321"


def test_drv_02_seats_boundaries(client, app):
    for email, seats, expected in [("a@ucp.edu.pk", 0, 400), ("b@ucp.edu.pk", 8, 400), ("c@ucp.edu.pk", 1, 201), ("d@ucp.edu.pk", 7, 201)]:
        add_user(app, email)
        login(client, email)
        response = client.post("/api/driver/apply", json={**CAR, "seats": seats, "plate": "P-" + email[0]})
        assert response.status_code == expected


def test_drv_03_missing_field_or_used_plate(client, app):
    add_user(app, "a@ucp.edu.pk")
    add_user(app, "b@ucp.edu.pk")
    login(client, "a@ucp.edu.pk")
    assert client.post("/api/driver/apply", json={**CAR, "make": ""}).status_code == 400
    client.post("/api/driver/apply", json=CAR)
    login(client, "b@ucp.edu.pk")
    assert client.post("/api/driver/apply", json=CAR).status_code == 409


def test_drv_04_cannot_apply_twice(client, app):
    add_user(app, "sara@ucp.edu.pk", driver_status="pending")
    login(client, "sara@ucp.edu.pk")
    assert client.post("/api/driver/apply", json={**CAR, "plate": "NEW-1"}).status_code == 409


def test_drv_05_admin_approves(client, app):
    driver = add_user(app, "bilal@ucp.edu.pk", driver_status="pending")
    add_user(app, "admin@ucp.edu.pk", role="admin")
    login(client, "admin@ucp.edu.pk")
    assert len(client.get("/api/admin/drivers").get_json()) == 1
    assert client.post(f"/api/admin/drivers/{driver}/approve").status_code == 200
    assert query(app, "SELECT driver_status FROM users WHERE id = ?", (driver,))["driver_status"] == "approved"
    assert query(app, "SELECT message FROM notifications WHERE user_id = ?", (driver,)) is not None


def test_drv_06_reject_needs_reason(client, app):
    driver = add_user(app, "bilal@ucp.edu.pk", driver_status="pending")
    add_user(app, "admin@ucp.edu.pk", role="admin")
    login(client, "admin@ucp.edu.pk")
    assert client.post(f"/api/admin/drivers/{driver}/reject", json={"reason": ""}).status_code == 400
    assert client.post(f"/api/admin/drivers/{driver}/reject", json={"reason": "Licence photo unclear"}).status_code == 200
    assert query(app, "SELECT rejection_reason FROM users WHERE id = ?", (driver,))["rejection_reason"] == "Licence photo unclear"
    assert client.post(f"/api/admin/drivers/{driver}/approve").status_code == 404  # no longer pending


def test_drv_07_only_admins(client, app):
    add_user(app, "sara@ucp.edu.pk")
    login(client, "sara@ucp.edu.pk")
    assert client.get("/api/admin/users").status_code == 403


def test_drv_08_suspend_and_unsuspend(client, app):
    sara = add_user(app, "sara@ucp.edu.pk")
    admin = add_user(app, "admin@ucp.edu.pk", role="admin")
    login(client, "admin@ucp.edu.pk")
    assert len(client.get("/api/admin/users").get_json()) == 2
    client.post(f"/api/admin/users/{sara}/suspend")
    assert login(client.application.test_client(), "sara@ucp.edu.pk").status_code == 403
    client.post(f"/api/admin/users/{sara}/unsuspend")
    assert login(client.application.test_client(), "sara@ucp.edu.pk").status_code == 200
    assert client.post(f"/api/admin/users/{admin}/suspend").status_code == 400
    assert client.post("/api/admin/users/999/suspend").status_code == 404
