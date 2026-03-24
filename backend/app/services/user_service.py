from __future__ import annotations

import logging
from sqlalchemy import func

from ..extensions import db
from ..models import AiAnalysisLog, Alert, Expense, Plant, TelemetryLog, User, WorkOrder
from .analysis import run_analysis
from .simulator import simulator

logger = logging.getLogger(__name__)


ADMIN_EMAIL = "admin@solar.local"


def ensure_default_accounts() -> None:
    defaults = [
        ("admin@solar.local", "Admin@123", "System Admin", "admin"),
        ("user@solar.local", "User@123", "Demo User", "user"),
    ]
    for email, password, full_name, role in defaults:
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, full_name=full_name, role=role)
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            if role == "user":
                plant = Plant(
                    user_id=user.id,
                    site_name="Demo Plant",
                    location="Phoenix, AZ",
                    capacity_kw=500,
                    timezone="America/Phoenix",
                )
                db.session.add(plant)
                db.session.flush()
        db.session.commit()

    for plant in Plant.query.all():
        existing = TelemetryLog.query.filter_by(plant_id=plant.id).first()
        if not existing:
            simulator.seed_24h(plant.id)
        else:
            simulator.register_plant(plant.id)


def create_user_with_plant(payload: dict) -> dict:
    email = payload["email"].strip().lower()
    if User.query.filter_by(email=email).first():
        raise ValueError("Email already exists")

    user = User(email=email, full_name=payload["full_name"], role="user")
    user.set_password(payload["password"])
    db.session.add(user)
    db.session.flush()

    plant = Plant(
        user_id=user.id,
        site_name=payload["site_name"],
        location=payload["location"],
        capacity_kw=float(payload["capacity_kw"]),
        timezone=payload.get("timezone", "UTC"),
    )
    db.session.add(plant)
    db.session.commit()

    simulator.seed_24h(plant.id)

    latest = (
        TelemetryLog.query.filter_by(plant_id=plant.id)
        .order_by(TelemetryLog.timestamp.desc())
        .limit(30)
        .all()[::-1]
    )
    analysis = run_analysis(latest)
    return {
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name},
        "plant": {
            "id": plant.id,
            "site_name": plant.site_name,
            "location": plant.location,
            "capacity_kw": plant.capacity_kw,
        },
        "initial_telemetry": [_serialize_telemetry(x) for x in latest[-5:]],
        "analysis_preview": analysis,
    }


def delete_user_cascade(user_id: int) -> dict:
    user = User.query.get_or_404(user_id)
    if user.email == ADMIN_EMAIL or user.role == "admin":
        raise PermissionError("Cannot delete protected admin account")

    plant_ids = [p.id for p in user.plants]

    counts = {
        "plants": Plant.query.filter(Plant.id.in_(plant_ids)).count() if plant_ids else 0,
        "telemetry_logs": TelemetryLog.query.filter(TelemetryLog.plant_id.in_(plant_ids)).count() if plant_ids else 0,
        "alerts": Alert.query.filter(Alert.plant_id.in_(plant_ids)).count() if plant_ids else 0,
        "ai_analysis_logs": AiAnalysisLog.query.filter(AiAnalysisLog.plant_id.in_(plant_ids)).count() if plant_ids else 0,
        "expenses": Expense.query.filter(Expense.plant_id.in_(plant_ids)).count() if plant_ids else 0,
        "work_orders": WorkOrder.query.filter(WorkOrder.plant_id.in_(plant_ids)).count() if plant_ids else 0,
        "users": 1,
    }

    try:
        with db.session.begin_nested():
            db.session.delete(user)
        db.session.commit()
        for plant_id in plant_ids:
            simulator.unregister_plant(plant_id)
        logger.info("Deleted user_id=%s with cascade counts=%s", user_id, counts)
        return counts
    except Exception:
        db.session.rollback()
        raise


def _serialize_telemetry(t: TelemetryLog) -> dict:
    return {
        "timestamp": t.timestamp.isoformat(),
        "voltage": t.voltage,
        "current": t.current,
        "power": t.power,
        "irradiance": t.irradiance,
        "temperature": t.temperature,
        "efficiency": t.efficiency,
    }
