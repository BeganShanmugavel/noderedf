from __future__ import annotations

from statistics import mean, pstdev

from ..models import TelemetryLog


def operations_insights(telemetry: list[TelemetryLog]) -> dict:
    if not telemetry:
        return {
            "grid_stability_index": 0,
            "inverter_health_index": 0,
            "thermal_risk": "unknown",
            "recommendation": "No telemetry available for operations center.",
            "confidence": 0,
        }

    voltage_vals = [t.voltage for t in telemetry]
    temp_vals = [t.temperature for t in telemetry]
    eff_vals = [t.efficiency for t in telemetry]

    voltage_sigma = pstdev(voltage_vals) if len(voltage_vals) > 1 else 0
    grid_stability = max(0, min(100, 100 - (voltage_sigma * 2.8)))

    avg_temp = mean(temp_vals)
    avg_eff = mean(eff_vals)
    health = max(0, min(100, avg_eff - max(0, avg_temp - 35) * 1.2))

    if avg_temp > 45:
        thermal = "high"
    elif avg_temp > 36:
        thermal = "medium"
    else:
        thermal = "low"

    recommendation = (
        "Schedule inverter cooling inspection and filter cleaning."
        if thermal in {"high", "medium"}
        else "Operations nominal. Continue standard preventive maintenance cadence."
    )

    confidence = max(30, min(99, len(telemetry) * 2))

    return {
        "grid_stability_index": round(grid_stability, 2),
        "inverter_health_index": round(health, 2),
        "thermal_risk": thermal,
        "recommendation": recommendation,
        "confidence": round(confidence, 2),
    }
