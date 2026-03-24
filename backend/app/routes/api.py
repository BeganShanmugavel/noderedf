from __future__ import annotations

from flask import Blueprint, jsonify, request, g

from ..auth import auth_required, create_jwt
from ..extensions import db
from ..models import Plant, User
from ..services.data_service import dashboard_payload, parse_csv_and_store
from ..services.industrial_ai import operations_insights
from ..services.maintenance_service import create_work_order, list_work_orders
from ..services.user_service import create_user_with_plant, delete_user_cascade

api = Blueprint("api", __name__, url_prefix="/api")


@api.post("/auth/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_jwt(user)
    return jsonify(
        {
            "token": token,
            "user": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "role": user.role,
            },
        }
    )




@api.get("/me")
@auth_required(roles=["admin", "user"])
def me():
    return jsonify({
        "id": g.current_user.id,
        "email": g.current_user.email,
        "role": g.current_user.role,
        "plants": [
            {"id": p.id, "site_name": p.site_name, "location": p.location}
            for p in g.current_user.plants
        ],
    })
@api.post("/admin/users")
@auth_required(roles=["admin"])
def create_user():
    payload = request.get_json(silent=True) or {}
    required = ["email", "password", "full_name", "site_name", "location", "capacity_kw"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400
    try:
        result = create_user_with_plant(payload)
        return jsonify({"message": "User + plant created", **result}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@api.get("/admin/users")
@auth_required(roles=["admin"])
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify(
        [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "plants": [
                    {
                        "id": p.id,
                        "site_name": p.site_name,
                        "location": p.location,
                        "capacity_kw": p.capacity_kw,
                    }
                    for p in u.plants
                ],
            }
            for u in users
        ]
    )


@api.delete("/admin/users/<int:user_id>")
@auth_required(roles=["admin"])
def delete_user(user_id: int):
    try:
        counts = delete_user_cascade(user_id)
        return jsonify({"message": "User deleted with cascade cleanup", "deleted_counts": counts})
    except PermissionError as exc:
        return jsonify({"error": str(exc)}), 403


@api.post("/admin/plants/<int:plant_id>/upload-csv")
@auth_required(roles=["admin"])
def upload_csv(plant_id: int):
    plant = Plant.query.get_or_404(plant_id)
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "CSV file is required"}), 400
    try:
        content = file.read().decode("utf-8")
        result = parse_csv_and_store(plant.id, content)
        return jsonify({"message": "CSV ingested", **result})
    except Exception as exc:  # noqa: BLE001
        db.session.rollback()
        return jsonify({"error": f"CSV parsing failed: {exc}"}), 400




@api.get("/plants/<int:plant_id>/operations-center")
@auth_required(roles=["admin", "user"])
def operations_center(plant_id: int):
    plant = Plant.query.get_or_404(plant_id)
    if g.current_user.role != "admin" and plant.user_id != g.current_user.id:
        return jsonify({"error": "Forbidden for this plant"}), 403

    telemetry = (
        plant.telemetry_logs[-60:] if plant.telemetry_logs else []
    )
    return jsonify({
        "plant_id": plant_id,
        "insights": operations_insights(telemetry),
    })


@api.get("/plants/<int:plant_id>/work-orders")
@auth_required(roles=["admin", "user"])
def get_work_orders(plant_id: int):
    plant = Plant.query.get_or_404(plant_id)
    if g.current_user.role != "admin" and plant.user_id != g.current_user.id:
        return jsonify({"error": "Forbidden for this plant"}), 403

    orders = list_work_orders(plant_id)
    return jsonify([
        {
            "id": o.id,
            "title": o.title,
            "priority": o.priority,
            "status": o.status,
            "assigned_team": o.assigned_team,
            "notes": o.notes,
            "created_at": o.created_at.isoformat(),
        }
        for o in orders
    ])


@api.post("/admin/plants/<int:plant_id>/work-orders")
@auth_required(roles=["admin"])
def create_work_orders(plant_id: int):
    payload = request.get_json(silent=True) or {}
    order = create_work_order(plant_id, payload)
    return jsonify({
        "message": "Work order created",
        "work_order": {
            "id": order.id,
            "title": order.title,
            "priority": order.priority,
            "status": order.status,
            "assigned_team": order.assigned_team,
            "notes": order.notes,
        },
    }), 201
@api.get("/plants/<int:plant_id>/dashboard")
@auth_required(roles=["admin", "user"])
def dashboard(plant_id: int):
    plant = Plant.query.get_or_404(plant_id)
    if g.current_user.role != "admin" and plant.user_id != g.current_user.id:
        return jsonify({"error": "Forbidden for this plant"}), 403
    payload = dashboard_payload(plant_id)
    return jsonify(payload)
