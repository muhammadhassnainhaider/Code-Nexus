
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

import database
from app import create_app


def when(days, hour):
    day = datetime.now() + timedelta(days=days)
    return day.strftime("%Y-%m-%d") + f" {hour:02d}:00"


def seed():
    db = database.get_db()
    password = generate_password_hash("Password123")
    users = [
        ("Admin", "admin@ucp.edu.pk", "admin", "none"),
        ("Ahmed Raza", "ahmed@ucp.edu.pk", "user", "approved"),
        ("Fatima Noor", "fatima@umt.edu.pk", "user", "approved"),
        ("Bilal Khan", "bilal@lums.edu.pk", "user", "pending"),
        ("Sara Malik", "sara@ucp.edu.pk", "user", "none"),
        ("Usman Ali", "usman@umt.edu.pk", "user", "none"),
    ]
    for i, (name, email, role, status) in enumerate(users):
        db.execute(
            "INSERT INTO users (name, email, phone, password_hash, role, driver_status, licence_number) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, email, f"030012345{i:02d}", password, role, status, "LHR-" + str(10000 + i) if status != "none" else None),
        )
    db.execute("INSERT INTO vehicles (user_id, make, model, colour, plate, seats) VALUES (2, 'Toyota', 'Corolla', 'White', 'LEA-2231', 4)")
    db.execute("INSERT INTO vehicles (user_id, make, model, colour, plate, seats) VALUES (3, 'Honda', 'City', 'Grey', 'LEB-7782', 4)")
    db.execute("INSERT INTO vehicles (user_id, make, model, colour, plate, seats) VALUES (4, 'Suzuki', 'Alto', 'Red', 'LEC-1190', 3)")

    routes = [
        (2, "DHA Phase 5", "UCP Campus", "DHA", when(1, 8), 3, 250),
        (2, "DHA Phase 5", "UCP Campus", "DHA", when(2, 8), 3, 250),
        (3, "Gulberg III", "UMT Campus", "Gulberg", when(1, 9), 3, 200),
        (3, "Model Town", "UMT Campus", "Model Town", when(1, 8), 2, 150),
        (2, "DHA Phase 5", "UCP Campus", "DHA", when(-1, 8), 3, 250),  # yesterday, so it can be rated
    ]
    for r in routes:
        db.execute(
            "INSERT INTO routes (driver_id, origin, destination, pickup_area, departure_time, seats_total, seats_available, price) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (r[0], r[1], r[2], r[3], r[4], r[5], r[5], r[6]),
        )
    db.execute("INSERT INTO bookings (route_id, rider_id, seats, status) VALUES (5, 5, 1, 'accepted')")
    db.execute("UPDATE routes SET seats_available = 2 WHERE id = 5")
    db.execute("INSERT INTO bookings (route_id, rider_id, seats, status) VALUES (5, 6, 1, 'accepted')")
    db.execute("UPDATE routes SET seats_available = 1 WHERE id = 5")
    db.execute("INSERT INTO ratings (booking_id, rater_id, ratee_id, score, comment) VALUES (2, 6, 2, 5, 'On time and friendly')")
    db.commit()


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        database.init_db()
        seed()
    print("Demo data added. Log in with sara@ucp.edu.pk / Password123")
