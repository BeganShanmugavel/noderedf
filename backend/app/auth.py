from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from .models import User


def create_jwt(user: User) -> str:
    exp = datetime.now(tz=timezone.utc) + timedelta(hours=current_app.config["JWT_EXPIRES_HOURS"])
    payload = {
        "sub": user.id,
        "role": user.role,
        "email": user.email,
        "exp": exp,
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def _extract_token() -> str | None:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1]
    return None


def auth_required(roles: list[str] | None = None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            token = _extract_token()
            if not token:
                return jsonify({"error": "Missing Bearer token"}), 401
            try:
                data = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Session expired. Please log in again."}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401

            user = User.query.get(data.get("sub"))
            if not user or not user.is_active:
                return jsonify({"error": "User not found or inactive"}), 401

            if roles and user.role not in roles:
                return jsonify({"error": "Forbidden: insufficient permissions"}), 403

            g.current_user = user
            return func(*args, **kwargs)

        return wrapper

    return decorator
