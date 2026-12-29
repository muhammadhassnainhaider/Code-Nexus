"""Becoming a driver and the admin dashboard (FR4, FR5, FR6, FR20).
Owner: Ismail Tariq.

A user applies with their licence number and car. An admin then approves or
rejects them. Only approved drivers can offer rides.
"""
from flask import Blueprint, jsonify, request

from auth import admin_required, login_required
from database import get_db
from notifications import add_notification

bp = Blueprint("drivers", __name__)


@bp.post("/api/driver/apply")
@login_required
def apply(user):
    data = request.get_json() or {}
    licence = (data.get("licence_number") or "").strip()
    make = (data.get("make") or "").strip()
    model = (data.get("model") or "").strip()
    colour = (data.get("colour") or "").strip()
    plate = (data.get("plate") or "").strip().upper()
    seats = data.get("seats")

    if not licence or not make or not model or not colour or not plate:
        return jsonify({"error": "Please fill in every field"}), 400
    if not isinstance(seats, int) or seats < 1 or seats > 7:
        return jsonify({"error": "Seats must be a number from 1 to 7"}), 400
    if user["driver_status"] in ("pending", "approved"):
        return jsonify({"error": "You have already applied"}), 409

    db = get_db()
    if db.execute("SELECT id FROM vehicles WHERE plate = ?", (plate,)).fetchone():
        return jsonify({"error": "This number plate is already registered"}), 409

    db.execute("DELETE FROM vehicles WHERE user_id = ?", (user["id"],))  # if re-applying after rejection
    db.execute(
        "INSERT INTO vehicles (user_id, make, model, colour, plate, seats) VALUES (?, ?, ?, ?, ?, ?)",
        (user["id"], make, model, colour, plate, seats),
    )
    db.execute(
        "UPDATE users SET driver_status = 'pending', licence_number = ?, rejection_reason = NULL WHERE id = ?",
        (licence, user["id"]),
    )
    db.commit()
    return jsonify({"message": "Application sent. An admin will check it soon."}), 201


@bp.get("/api/driver/vehicle")
@login_required
def my_vehicle(user):
    row = get_db().execute("SELECT * FROM vehicles WHERE user_id = ?", (user["id"],)).fetchone()
    return jsonify(dict(row) if row else None)


@bp.get("/api/admin/drivers")
@admin_required
def pending_drivers(admin):
    rows = get_db().execute(
        "SELECT u.id, u.name, u.email, u.licence_number, v.make, v.model, v.colour, v.plate, v.seats "
        "FROM users u JOIN vehicles v ON v.user_id = u.id WHERE u.driver_status = 'pending'"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/api/admin/drivers/<int:user_id>/approve")
@admin_required
def approve_driver(admin, user_id):
    db = get_db()
    driver = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if driver is None or driver["driver_status"] != "pending":
        return jsonify({"error": "No pending application for this user"}), 404
    db.execute("UPDATE users SET driver_status = 'approved' WHERE id = ?", (user_id,))
    add_notification(user_id, "Your driver application was approved. You can now offer rides.")
    db.commit()
    return jsonify({"message": "Driver approved"})


@bp.post("/api/admin/drivers/<int:user_id>/reject")
@admin_required
def reject_driver(admin, user_id):
    reason = ((request.get_json() or {}).get("reason") or "").strip()
    if not reason:
        return jsonify({"error": "Please give a reason"}), 400
    db = get_db()
    driver = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if driver is None or driver["driver_status"] != "pending":
        return jsonify({"error": "No pending application for this user"}), 404
    db.execute(
        "UPDATE users SET driver_status = 'rejected', rejection_reason = ? WHERE id = ?", (reason, user_id)
    )
    add_notification(user_id, "Your driver application was rejected: " + reason)
    db.commit()
    return jsonify({"message": "Driver rejected"})


@bp.get("/api/admin/users")
@admin_required
def list_users(admin):
    rows = get_db().execute(
        "SELECT id, name, email, role, driver_status, is_suspended FROM users ORDER BY id"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/api/admin/users/<int:user_id>/suspend")
@admin_required
def suspend_user(admin, user_id):
    """Suspend (block) a user's account (FR20)."""
    return set_suspended(admin, user_id, 1)


@bp.post("/api/admin/users/<int:user_id>/unsuspend")
@admin_required
def unsuspend_user(admin, user_id):
    return set_suspended(admin, user_id, 0)


def set_suspended(admin, user_id, value):
    if user_id == admin["id"]:
        return jsonify({"error": "You cannot suspend yourself"}), 400
    db = get_db()
    if db.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone() is None:
        return jsonify({"error": "User not found"}), 404
    db.execute("UPDATE users SET is_suspended = ? WHERE id = ?", (value, user_id))
    db.commit()
    return jsonify({"message": "Saved"})
