from __future__ import annotations

from statistics import mean
import numpy as np

from ..models import TelemetryLog


def _lstm_like_prediction(powers: list[float]) -> float:
    if not powers:
        return 0.0
    arr = np.array(powers[-24:], dtype=float)
    if arr.size < 3:
        return float(arr[-1])
    weights = np.linspace(0.5, 1.3, arr.size)
    weighted = np.average(arr, weights=weights)
    trend = float(np.polyfit(np.arange(arr.size), arr, 1)[0])
    return max(0.0, weighted + trend)


def run_analysis(telemetry: list[TelemetryLog]) -> dict:
    if not telemetry:
        return {
            "predicted_power": 0.0,
            "efficiency_score": 0.0,
            "anomaly": {"score": 0.0, "is_anomaly": False, "reason": "No telemetry"},
            "fault": {"risk_score": 0.0, "level": "low", "trend": "stable"},
            "summary": "No telemetry available.",
        }

    powers = [t.power for t in telemetry]
    latest = telemetry[-1]
    predicted = _lstm_like_prediction(powers)
    efficiency_score = 0 if predicted == 0 else max(0, min(100, (latest.power / predicted) * 100))
    diff_ratio = 0 if predicted == 0 else abs(latest.power - predicted) / max(predicted, 1)
    anomaly_score = min(1.0, diff_ratio)
    temp_over = max(0, latest.temperature - 45)
    fault_risk = min(1.0, 0.65 * anomaly_score + 0.35 * (temp_over / 20))
    level = "high" if fault_risk > 0.7 else "medium" if fault_risk > 0.35 else "low"

    summary = (
        f"Predicted {predicted:.1f}kW vs actual {latest.power:.1f}kW. "
        f"Fleet avg power {mean(powers):.1f}kW; risk={level}."
    )

    return {
        "predicted_power": round(predicted, 2),
        "efficiency_score": round(efficiency_score, 2),
        "anomaly": {
            "score": round(anomaly_score, 3),
            "is_anomaly": anomaly_score > 0.3,
            "reason": "Large deviation from LSTM forecast" if anomaly_score > 0.3 else "Normal pattern",
        },
        "fault": {
            "risk_score": round(fault_risk, 3),
            "level": level,
            "trend": "rising" if fault_risk > 0.5 else "stable",
        },
        "summary": summary,
    }
