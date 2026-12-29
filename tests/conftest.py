import os
import sys
import tempfile
from datetime import datetime, timedelta

import pytest
from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database  # noqa: E402
from app import create_app  # noqa: E402

PASSWORD = "Password123"


@pytest.fixture
def app():
    handle, path = tempfile.mkstemp()
    app = create_app({"TESTING": True, "DATABASE": path, "SECRET_KEY": "test"})
    with app.app_context():
        database.init_db()
    yield app
    os.close(handle)
    os.unlink(path)


@pytest.fixture
def client(app):
    return app.test_client()


def time_from_now(days=0, hours=0, minutes=0):

    t = datetime.now() + timedelta(days=days, hours=hours, minutes=minutes)
    return t.strftime("%Y-%m-%d %H:%M")


def add_user(app, email, role="user", driver_status="none", seats=4, suspended=0):

    with app.app_context():
        db = database.get_db()
        cursor = db.execute(
            "INSERT INTO users (name, email, phone, password_hash, role, driver_status, is_suspended) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (email.split("@")[0].title(), email, "03001234567", generate_password_hash(PASSWORD), role, driver_status, suspended),
        )
        user_id = cursor.lastrowid
        if driver_status in ("approved", "pending"):
            db.execute(
                "INSERT INTO vehicles (user_id, make, model, colour, plate, seats) VALUES (?, 'Toyota', 'Corolla', 'White', ?, ?)",
                (user_id, f"LEA-{user_id:04d}", seats),
            )
        db.commit()
        return user_id


def login(client, email):
    return client.post("/api/login", json={"email": email, "password": PASSWORD})


def add_route(app, driver_id, when=None, seats=3, area="DHA", price=200):
    with app.app_context():
        db = database.get_db()
        cursor = db.execute(
            "INSERT INTO routes (driver_id, origin, destination, pickup_area, departure_time, seats_total, seats_available, price) "
            "VALUES (?, 'DHA Phase 5', 'UCP Campus', ?, ?, ?, ?, ?)",
            (driver_id, area, when or time_from_now(days=1), seats, seats, price),
        )
        db.commit()
        return cursor.lastrowid


def add_booking(app, route_id, rider_id, seats=1, status="pending"):
    with app.app_context():
        db = database.get_db()
        cursor = db.execute(
            "INSERT INTO bookings (route_id, rider_id, seats, status) VALUES (?, ?, ?, ?)", (route_id, rider_id, seats, status)
        )
        db.commit()
        return cursor.lastrowid


def query(app, sql, args=()):
    with app.app_context():
        return database.get_db().execute(sql, args).fetchone()
