
from functools import wraps

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

bp = Blueprint("auth", __name__)


def is_university_email(email, allowed_domains):
    """Return True if the email ends with an allowed university domain (FR2).

    Subdomains also count, e.g. student.ucp.edu.pk is allowed if ucp.edu.pk is.
    """
    if not email or email.count("@") != 1:
        return False
    name, domain = email.lower().split("@")
    if not name or not domain:
        return False
    for allowed in allowed_domains:
        if domain == allowed or domain.endswith("." + allowed):
            return True
    return False


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify({"error": "Please log in first"}), 401
        if user["is_suspended"]:
            return jsonify({"error": "Your account is suspended"}), 403
        return view(user, *args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(user, *args, **kwargs):
        if user["role"] != "admin":
            return jsonify({"error": "Admins only"}), 403
        return view(user, *args, **kwargs)
    return wrapped


def user_to_dict(user):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "phone": user["phone"],
        "role": user["role"],
        "driver_status": user["driver_status"],
        "rejection_reason": user["rejection_reason"],
    }


@bp.post("/api/register")
def register():
    """Create a new account (FR1, FR2)."""
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    if not name or not email or not phone:
        return jsonify({"error": "Name, email and phone are required"}), 400
    if not is_university_email(email, current_app.config["ALLOWED_DOMAINS"]):
        return jsonify({"error": "Please use your university email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    db = get_db()
    if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
        return jsonify({"error": "This email is already registered"}), 409

    cursor = db.execute(
        "INSERT INTO users (name, email, phone, password_hash) VALUES (?, ?, ?, ?)",
        (name, email, phone, generate_password_hash(password)),
    )
    db.commit()
    return jsonify({"id": cursor.lastrowid, "message": "Account created"}), 201


@bp.post("/api/login")
def login():
    """Log in with email and password (FR3)."""
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Wrong email or password"}), 401
    if user["is_suspended"]:
        return jsonify({"error": "Your account is suspended"}), 403

    session.clear()
    session["user_id"] = user["id"]
    return jsonify(user_to_dict(user))


@bp.post("/api/logout")
def logout():
    """Log out (FR3)."""
    session.clear()
    return jsonify({"message": "Logged out"})


@bp.get("/api/me")
@login_required
def me(user):
    """Return the logged-in user's details."""
    return jsonify(user_to_dict(user))
