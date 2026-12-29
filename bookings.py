
from flask import Blueprint, jsonify, request

from auth import login_required
from database import get_db
from notifications import add_notification
from rides import now_text

bp = Blueprint("bookings", __name__)


@bp.post("/api/bookings")
@login_required
def request_seat(user):
    data = request.get_json() or {}
    route_id = data.get("route_id")
    seats = data.get("seats")

    db = get_db()
    route = db.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if route is None or route["status"] != "active":
        return jsonify({"error": "Ride not found"}), 404
    if route["driver_id"] == user["id"]:
        return jsonify({"error": "You cannot book your own ride"}), 400
    if route["departure_time"] <= now_text():
        return jsonify({"error": "This ride has already left"}), 400
    if not isinstance(seats, int) or seats < 1:
        return jsonify({"error": "Ask for at least 1 seat"}), 400
    if seats > route["seats_available"]:
        return jsonify({"error": f"Only {route['seats_available']} seat(s) left"}), 400
    already = db.execute(
        "SELECT id FROM bookings WHERE route_id = ? AND rider_id = ? AND status IN ('pending', 'accepted')",
        (route_id, user["id"]),
    ).fetchone()
    if already:
        return jsonify({"error": "You have already booked this ride"}), 409

    cursor = db.execute(
        "INSERT INTO bookings (route_id, rider_id, seats) VALUES (?, ?, ?)", (route_id, user["id"], seats)
    )
    add_notification(route["driver_id"], f"{user['name']} asked for {seats} seat(s) on your ride at {route['departure_time']}.")
    db.commit()
    return jsonify({"id": cursor.lastrowid, "message": "Request sent to the driver"}), 201


@bp.get("/api/bookings/mine")
@login_required
def my_bookings(user):
    rows = get_db().execute(
        """
        SELECT b.id, b.seats, b.status, r.id AS route_id, r.origin, r.destination,
               r.departure_time, r.price, r.driver_id, u.name AS driver_name,
               (r.departure_time <= ?) AS ride_finished,
               EXISTS (SELECT 1 FROM ratings WHERE booking_id = b.id AND rater_id = ?) AS already_rated
        FROM bookings b
        JOIN routes r ON r.id = b.route_id
        JOIN users u ON u.id = r.driver_id
        WHERE b.rider_id = ?
        ORDER BY r.departure_time DESC
        """,
        (now_text(), user["id"], user["id"]),
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.get("/api/routes/<int:route_id>/requests")
@login_required
def route_requests(user, route_id):
    db = get_db()
    route = db.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if route is None:
        return jsonify({"error": "Ride not found"}), 404
    if route["driver_id"] != user["id"]:
        return jsonify({"error": "This is not your ride"}), 403
    rows = db.execute(
        """
        SELECT b.id, b.seats, b.status, u.name AS rider_name, u.id AS rider_id,
               (? >= ?) AS ride_finished,
               EXISTS (SELECT 1 FROM ratings WHERE booking_id = b.id AND rater_id = ?) AS already_rated
        FROM bookings b JOIN users u ON u.id = b.rider_id
        WHERE b.route_id = ? ORDER BY b.id
        """,
        (now_text(), route["departure_time"], user["id"], route_id),
    ).fetchall()
    return jsonify([dict(row) for row in rows])


def load_booking_for_driver(user, booking_id):
    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if booking is None:
        return None, None, (jsonify({"error": "Booking not found"}), 404)
    route = db.execute("SELECT * FROM routes WHERE id = ?", (booking["route_id"],)).fetchone()
    if route["driver_id"] != user["id"]:
        return None, None, (jsonify({"error": "This is not your ride"}), 403)
    if booking["status"] != "pending":
        return None, None, (jsonify({"error": "This request was already answered"}), 409)
    return booking, route, None


@bp.post("/api/bookings/<int:booking_id>/accept")
@login_required
def accept(user, booking_id):
    """The driver accepts a request and the seats are taken (FR9).

    The UPDATE only works if enough seats are left, so two quick accepts can
    never give away the same last seat (NFR7).
    """
    booking, route, error = load_booking_for_driver(user, booking_id)
    if error:
        return error
    db = get_db()
    result = db.execute(
        "UPDATE routes SET seats_available = seats_available - ? WHERE id = ? AND seats_available >= ?",
        (booking["seats"], route["id"], booking["seats"]),
    )
    if result.rowcount == 0:
        db.rollback()
        return jsonify({"error": "Not enough seats left"}), 409
    db.execute("UPDATE bookings SET status = 'accepted' WHERE id = ?", (booking_id,))
    add_notification(booking["rider_id"], f"Your request for the ride at {route['departure_time']} was accepted.")
    db.commit()
    return jsonify({"message": "Request accepted"})


@bp.post("/api/bookings/<int:booking_id>/decline")
@login_required
def decline(user, booking_id):
    booking, route, error = load_booking_for_driver(user, booking_id)
    if error:
        return error
    db = get_db()
    db.execute("UPDATE bookings SET status = 'declined' WHERE id = ?", (booking_id,))
    add_notification(booking["rider_id"], f"Your request for the ride at {route['departure_time']} was declined.")
    db.commit()
    return jsonify({"message": "Request declined"})


@bp.post("/api/bookings/<int:booking_id>/cancel")
@login_required
def cancel(user, booking_id):
    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if booking is None:
        return jsonify({"error": "Booking not found"}), 404
    if booking["rider_id"] != user["id"]:
        return jsonify({"error": "This is not your booking"}), 403
    if booking["status"] not in ("pending", "accepted"):
        return jsonify({"error": "This booking is already closed"}), 409
    route = db.execute("SELECT * FROM routes WHERE id = ?", (booking["route_id"],)).fetchone()
    if route["departure_time"] <= now_text():
        return jsonify({"error": "The ride has already left"}), 400

    if booking["status"] == "accepted":
        db.execute("UPDATE routes SET seats_available = seats_available + ? WHERE id = ?", (booking["seats"], route["id"]))
    db.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
    add_notification(route["driver_id"], f"{user['name']} cancelled their booking for {route['departure_time']}.")
    db.commit()
    return jsonify({"message": "Booking cancelled"})


@bp.post("/api/ratings")
@login_required
def rate(user):
    """Rate the other person 1 to 5 stars after the ride (FR13).

    The rider rates the driver, and the driver rates the rider. Each person
    can rate a booking only once.
    """
    data = request.get_json() or {}
    booking_id = data.get("booking_id")
    score = data.get("score")
    comment = (data.get("comment") or "").strip()

    if not isinstance(score, int) or score < 1 or score > 5:
        return jsonify({"error": "Score must be a whole number from 1 to 5"}), 400
    if len(comment) > 300:
        return jsonify({"error": "Comment can be at most 300 characters"}), 400

    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if booking is None:
        return jsonify({"error": "Booking not found"}), 404
    route = db.execute("SELECT * FROM routes WHERE id = ?", (booking["route_id"],)).fetchone()

    if user["id"] == booking["rider_id"]:
        ratee_id = route["driver_id"]
    elif user["id"] == route["driver_id"]:
        ratee_id = booking["rider_id"]
    else:
        return jsonify({"error": "You were not on this ride"}), 403

    if booking["status"] != "accepted":
        return jsonify({"error": "You can only rate a ride that happened"}), 400
    if route["departure_time"] > now_text():
        return jsonify({"error": "You can rate after the ride"}), 400
    if db.execute("SELECT id FROM ratings WHERE booking_id = ? AND rater_id = ?", (booking_id, user["id"])).fetchone():
        return jsonify({"error": "You already rated this ride"}), 409

    db.execute(
        "INSERT INTO ratings (booking_id, rater_id, ratee_id, score, comment) VALUES (?, ?, ?, ?, ?)",
        (booking_id, user["id"], ratee_id, score, comment),
    )
    db.commit()
    return jsonify({"message": "Thank you for rating"}), 201
