from __future__ import annotations

from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
from .extensions import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.Enum("admin", "user", name="user_roles"), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    plants = db.relationship(
        "Plant", backref="owner", cascade="all, delete-orphan", passive_deletes=True
    )

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Plant(db.Model, TimestampMixin):
    __tablename__ = "plants"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    site_name = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    capacity_kw = db.Column(db.Float, nullable=False)
    timezone = db.Column(db.String(64), nullable=False, default="UTC")
    status = db.Column(db.String(40), default="active", nullable=False)

    telemetry_logs = db.relationship(
        "TelemetryLog", backref="plant", cascade="all, delete-orphan", passive_deletes=True
    )
    alerts = db.relationship(
        "Alert", backref="plant", cascade="all, delete-orphan", passive_deletes=True
    )
    ai_analysis_logs = db.relationship(
        "AiAnalysisLog", backref="plant", cascade="all, delete-orphan", passive_deletes=True
    )
    expenses = db.relationship(
        "Expense", backref="plant", cascade="all, delete-orphan", passive_deletes=True
    )
    work_orders = db.relationship(
        "WorkOrder", backref="plant", cascade="all, delete-orphan", passive_deletes=True
    )


class TelemetryLog(db.Model):
    __tablename__ = "telemetry_logs"
    __table_args__ = (
        db.Index("idx_telemetry_plant_ts", "plant_id", "timestamp"),
    )

    id = db.Column(db.BigInteger, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey("plants.id", ondelete="CASCADE"), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    voltage = db.Column(db.Float, nullable=False)
    current = db.Column(db.Float, nullable=False)
    power = db.Column(db.Float, nullable=False)
    irradiance = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    efficiency = db.Column(db.Float, nullable=False)
    source = db.Column(db.String(24), nullable=False, default="simulator")


class Alert(db.Model, TimestampMixin):
    __tablename__ = "alerts"

    id = db.Column(db.BigInteger, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    severity = db.Column(db.Enum("low", "medium", "high", name="alert_severity"), nullable=False)
    category = db.Column(db.String(64), nullable=False)
    message = db.Column(db.String(500), nullable=False)


class AiAnalysisLog(db.Model, TimestampMixin):
    __tablename__ = "ai_analysis_logs"

    id = db.Column(db.BigInteger, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    predicted_power = db.Column(db.Float, nullable=False)
    efficiency_score = db.Column(db.Float, nullable=False)
    anomaly_score = db.Column(db.Float, nullable=False)
    fault_risk_score = db.Column(db.Float, nullable=False)
    summary = db.Column(db.String(500), nullable=False)


class Expense(db.Model, TimestampMixin):
    __tablename__ = "expenses"

    id = db.Column(db.BigInteger, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(120), nullable=False)
    note = db.Column(db.String(500), nullable=True)



class WorkOrder(db.Model, TimestampMixin):
    __tablename__ = "work_orders"

    id = db.Column(db.BigInteger, primary_key=True)
    plant_id = db.Column(db.Integer, db.ForeignKey("plants.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    priority = db.Column(db.Enum("low", "medium", "high", name="work_order_priority"), nullable=False, default="medium")
    status = db.Column(db.Enum("open", "in_progress", "closed", name="work_order_status"), nullable=False, default="open")
    assigned_team = db.Column(db.String(120), nullable=False, default="Field Ops")
    notes = db.Column(db.String(500), nullable=True)
