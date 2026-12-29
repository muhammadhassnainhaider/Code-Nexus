
from flask import Blueprint, jsonify, request

from auth import admin_required, login_required
from database import get_db
from notifications import add_notification

bp = Blueprint("safety", __name__)

EMERGENCY_NUMBERS = [
    {"name": "Rescue 1122", "number": "1122"},
    {"name": "Police", "number": "15"},
]


@bp.post("/api/sos")
@login_required
def sos(user):
    
    booking_id = (request.get_json() or {}).get("booking_id")
    db = get_db()
    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if booking is None:
        return jsonify({"error": "Booking not found"}), 404
    route = db.execute("SELECT * FROM routes WHERE id = ?", (booking["route_id"],)).fetchone()
    if user["id"] not in (booking["rider_id"], route["driver_id"]):
        return jsonify({"error": "You are not on this ride"}), 403
    if booking["status"] != "accepted":
        return jsonify({"error": "SOS is only for accepted rides"}), 400

    db.execute("INSERT INTO sos_alerts (booking_id, user_id) VALUES (?, ?)", (booking_id, user["id"]))
    for admin in db.execute("SELECT id FROM users WHERE role = 'admin'").fetchall():
        add_notification(admin["id"], f"SOS from {user['name']} on the ride from {route['origin']} at {route['departure_time']}.")
    db.commit()
    return jsonify({"message": "Alert sent to the admins", "emergency_numbers": EMERGENCY_NUMBERS})


@bp.post("/api/reports")
@login_required
def report_user(user):
    data = request.get_json() or {}
    reported_id = data.get("user_id")
    reason = (data.get("reason") or "").strip()

    if reported_id == user["id"]:
        return jsonify({"error": "You cannot report yourself"}), 400
    if len(reason) < 5:
        return jsonify({"error": "Please explain what happened (at least 5 characters)"}), 400
    db = get_db()
    if db.execute("SELECT id FROM users WHERE id = ?", (reported_id,)).fetchone() is None:
        return jsonify({"error": "User not found"}), 404

    db.execute("INSERT INTO reports (reporter_id, reported_id, reason) VALUES (?, ?, ?)", (user["id"], reported_id, reason))
    db.commit()
    return jsonify({"message": "Report sent to the admins"}), 201


@bp.get("/api/admin/reports")
@admin_required
def list_reports(admin):
    rows = get_db().execute(
        "SELECT r.id, r.reason, r.created_at, a.name AS reporter, b.name AS reported, b.id AS reported_id "
        "FROM reports r JOIN users a ON a.id = r.reporter_id JOIN users b ON b.id = r.reported_id "
        "WHERE r.status = 'open' ORDER BY r.id DESC"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/api/admin/reports/<int:report_id>/close")
@admin_required
def close_report(admin, report_id):
    db = get_db()
    result = db.execute("UPDATE reports SET status = 'closed' WHERE id = ?", (report_id,))
    if result.rowcount == 0:
        return jsonify({"error": "Report not found"}), 404
    db.commit()
    return jsonify({"message": "Report closed"})


@bp.get("/api/admin/sos")
@admin_required
def list_sos(admin):
    rows = get_db().execute(
        "SELECT s.id, s.created_at, u.name AS user_name, u.phone, r.origin, r.destination, r.departure_time "
        "FROM sos_alerts s JOIN users u ON u.id = s.user_id "
        "JOIN bookings b ON b.id = s.booking_id JOIN routes r ON r.id = b.route_id ORDER BY s.id DESC"
    ).fetchall()
    return jsonify([dict(row) for row in rows])
