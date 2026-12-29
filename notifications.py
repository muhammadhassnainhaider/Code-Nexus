
from flask import Blueprint, jsonify

from auth import login_required
from database import get_db

bp = Blueprint("notifications", __name__)


def add_notification(user_id, message):
    """Save a message for a user. The caller must call db.commit()."""
    get_db().execute(
        "INSERT INTO notifications (user_id, message) VALUES (?, ?)", (user_id, message)
    )


@bp.get("/api/notifications")
@login_required
def list_notifications(user):
    """Return the user's 50 newest notifications."""
    rows = get_db().execute(
        "SELECT id, message, is_read, created_at FROM notifications "
        "WHERE user_id = ? ORDER BY id DESC LIMIT 50",
        (user["id"],),
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/api/notifications/read")
@login_required
def mark_all_read(user):
    """Mark all of the user's notifications as read."""
    db = get_db()
    db.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user["id"],))
    db.commit()
    return jsonify({"message": "All marked as read"})
