
from datetime import datetime

from flask import Blueprint, jsonify, request

from auth import login_required
from database import get_db
from notifications import add_notification

bp = Blueprint("rides", __name__)

# Pickup areas in Lahore that riders and drivers choose from (FR10).
AREAS = [
    "DHA", "Gulberg", "Johar Town", "Model Town", "Township", "Wapda Town",
    "Bahria Town", "Cantt", "Iqbal Town", "Garden Town",
]

MAX_PRICE = 1000  # rupees per seat, so prices stay fair


def now_text():
   
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def valid_time(text):
    
    try:
        datetime.strptime(text, "%Y-%m-%d %H:%M")
        return True
    except (TypeError, ValueError):
        return False


@bp.get("/api/areas")
def areas():
   
    return jsonify(AREAS)


@bp.post("/api/routes")
@login_required
def create_route(user):
   
    if user["driver_status"] != "approved":
        return jsonify({"error": "Only approved drivers can offer rides"}), 403

    data = request.get_json() or {}
    origin = (data.get("origin") or "").strip()
    destination = (data.get("destination") or "").strip()
    pickup_area = data.get("pickup_area")
    departure = (data.get("departure_time") or "").strip()
    seats = data.get("seats")
    price = data.get("price")

    db = get_db()
    vehicle = db.execute("SELECT * FROM vehicles WHERE user_id = ?", (user["id"],)).fetchone()

    if not origin or not destination:
        return jsonify({"error": "Origin and destination are required"}), 400
    if pickup_area not in AREAS:
        return jsonify({"error": "Choose a pickup area from the list"}), 400
    if not valid_time(departure):
        return jsonify({"error": "Departure time must look like 2026-01-31 08:00"}), 400
    if departure <= now_text():
        return jsonify({"error": "Departure time must be in the future"}), 400
    if not isinstance(seats, int) or seats < 1 or seats > vehicle["seats"]:
        return jsonify({"error": f"Seats must be from 1 to {vehicle['seats']}"}), 400
    if not isinstance(price, int) or price < 1 or price > MAX_PRICE:
        return jsonify({"error": f"Price must be from 1 to {MAX_PRICE} rupees"}), 400

    cursor = db.execute(
        "INSERT INTO routes (driver_id, origin, destination, pickup_area, departure_time, "
        "seats_total, seats_available, price) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (user["id"], origin, destination, pickup_area, departure, seats, seats, price),
    )
    db.commit()
    return jsonify({"id": cursor.lastrowid, "message": "Ride published"}), 201


@bp.get("/api/routes/mine")
@login_required
def my_routes(user):
    rows = get_db().execute(
        "SELECT * FROM routes WHERE driver_id = ? ORDER BY departure_time", (user["id"],)
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/api/routes/<int:route_id>/cancel")
@login_required
def cancel_route(user, route_id):
    db = get_db()
    route = db.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if route is None:
        return jsonify({"error": "Ride not found"}), 404
    if route["driver_id"] != user["id"]:
        return jsonify({"error": "This is not your ride"}), 403
    if route["status"] != "active":
        return jsonify({"error": "This ride is already cancelled"}), 409

    bookings = db.execute(
        "SELECT * FROM bookings WHERE route_id = ? AND status IN ('pending', 'accepted')", (route_id,)
    ).fetchall()
    for booking in bookings:
        add_notification(booking["rider_id"], f"The ride from {route['origin']} on {route['departure_time']} was cancelled by the driver.")
    db.execute("UPDATE bookings SET status = 'cancelled' WHERE route_id = ? AND status IN ('pending', 'accepted')", (route_id,))
    db.execute("UPDATE routes SET status = 'cancelled' WHERE id = ?", (route_id,))
    db.commit()
    return jsonify({"message": "Ride cancelled"})


@bp.get("/api/search")
@login_required
def search(user):
  
    area = request.args.get("area")
    date = request.args.get("date", "")
    time_from = request.args.get("from", "00:00")
    time_to = request.args.get("to", "23:59")
    try:
        seats = int(request.args.get("seats", 1))
    except ValueError:
        seats = 0

    if area not in AREAS:
        return jsonify({"error": "Choose a pickup area from the list"}), 400
    if not valid_time(f"{date} {time_from}") or not valid_time(f"{date} {time_to}"):
        return jsonify({"error": "Please enter a valid date and times"}), 400
    if time_to <= time_from:
        return jsonify({"error": "The 'to' time must be after the 'from' time"}), 400
    if seats < 1:
        return jsonify({"error": "Seats must be at least 1"}), 400

    rows = get_db().execute(
        """
        SELECT r.*, u.name AS driver_name,
               v.make, v.model, v.colour,
               (SELECT ROUND(AVG(score), 1) FROM ratings WHERE ratee_id = u.id) AS driver_rating,
               (SELECT COUNT(*) FROM ratings WHERE ratee_id = u.id) AS rating_count
        FROM routes r
        JOIN users u ON u.id = r.driver_id
        JOIN vehicles v ON v.user_id = u.id
        WHERE r.status = 'active'
          AND r.pickup_area = ?
          AND r.departure_time BETWEEN ? AND ?
          AND r.departure_time > ?
          AND r.seats_available >= ?
          AND r.driver_id != ?
          AND u.is_suspended = 0
        ORDER BY r.departure_time
        """,
        (area, f"{date} {time_from}", f"{date} {time_to}", now_text(), seats, user["id"]),
    ).fetchall()
    return jsonify([dict(row) for row in rows])
