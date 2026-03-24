from __future__ import annotations

import csv
from datetime import datetime, timedelta
from io import StringIO

from ..extensions import db
from ..models import AiAnalysisLog, Alert, Plant, TelemetryLog
from .analysis import run_analysis
from .weather import weather_for_plant


def parse_csv_and_store(plant_id: int, content: str) -> dict:
    reader = csv.DictReader(StringIO(content))
    rows = []
    for row in reader:
        rows.append(
            TelemetryLog(
                plant_id=plant_id,
                timestamp=datetime.fromisoformat(row["timestamp"]),
                voltage=float(row["voltage"]),
                current=float(row["current"]),
                power=float(row["power"]),
                irradiance=float(row["irradiance"]),
                temperature=float(row["temperature"]),
                efficiency=float(row["efficiency"]),
                source="csv",
            )
        )
    if rows:
        db.session.bulk_save_objects(rows)
        db.session.commit()
    latest = (
        TelemetryLog.query.filter_by(plant_id=plant_id)
        .order_by(TelemetryLog.timestamp.desc())
        .limit(40)
        .all()[::-1]
    )
    analysis = run_analysis(latest)
    return {"inserted": len(rows), "analysis_preview": analysis}


def _fallback_telemetry(plant_id: int) -> list[TelemetryLog]:
    now = datetime.utcnow().replace(second=0, microsecond=0)
    items = []
    for i in range(15):
        ts = now - timedelta(minutes=5 * (14 - i))
        items.append(
            TelemetryLog(
                plant_id=plant_id,
                timestamp=ts,
                voltage=550,
                current=80 + i,
                power=42 + (i * 0.8),
                irradiance=700 + i * 5,
                temperature=30 + i * 0.2,
                efficiency=82,
                source="demo-fallback",
            )
        )
    return items


def dashboard_payload(plant_id: int) -> dict:
    plant = Plant.query.get_or_404(plant_id)
    telemetry = (
        TelemetryLog.query.filter_by(plant_id=plant_id)
        .order_by(TelemetryLog.timestamp.desc())
        .limit(60)
        .all()[::-1]
    )
    used_fallback = False
    if not telemetry:
        telemetry = _fallback_telemetry(plant_id)
        used_fallback = True

    analysis = run_analysis(telemetry)
    weather = weather_for_plant(plant.location)

    ai_log = AiAnalysisLog(
        plant_id=plant_id,
        predicted_power=analysis["predicted_power"],
        efficiency_score=analysis["efficiency_score"],
        anomaly_score=analysis["anomaly"]["score"],
        fault_risk_score=analysis["fault"]["risk_score"],
        summary=analysis["summary"],
    )
    db.session.add(ai_log)

    alerts = []
    if analysis["anomaly"]["is_anomaly"]:
        alert = Alert(plant_id=plant_id, severity="medium", category="anomaly", message=analysis["anomaly"]["reason"])
        db.session.add(alert)
        alerts.append(alert)

    db.session.commit()

    latest = telemetry[-1]
    return {
        "latest_telemetry": {
            "timestamp": latest.timestamp.isoformat(),
            "voltage": latest.voltage,
            "current": latest.current,
            "power": latest.power,
            "irradiance": latest.irradiance,
            "temperature": latest.temperature,
            "efficiency": latest.efficiency,
            "source": latest.source,
        },
        "prediction": {"predicted_power": analysis["predicted_power"], "efficiency_score": analysis["efficiency_score"]},
        "anomaly": analysis["anomaly"],
        "fault": analysis["fault"],
        "weather": weather,
        "weather_analysis": weather["analysis"],
        "platform_status": {
            "simulator_fallback": used_fallback,
            "service_health": "healthy",
            "active_alerts": len(alerts),
        },
        "alerts": [
            {"severity": a.severity, "category": a.category, "message": a.message, "created_at": a.created_at.isoformat()}
            for a in alerts
        ],
        "plant_profile": {
            "id": plant.id,
            "site_name": plant.site_name,
            "location": plant.location,
            "capacity_kw": plant.capacity_kw,
            "timezone": plant.timezone,
            "owner": plant.owner.email,
        },
    }
