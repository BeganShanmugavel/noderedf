from datetime import datetime, timedelta

from app.models import TelemetryLog
from app.services.analysis import run_analysis


def test_run_analysis_returns_prediction_and_scores():
    now = datetime.utcnow()
    telemetry = [
        TelemetryLog(
            plant_id=1,
            timestamp=now - timedelta(minutes=idx),
            voltage=550,
            current=80,
            power=40 + idx * 0.2,
            irradiance=700,
            temperature=30,
            efficiency=82,
            source="test",
        )
        for idx in range(30)
    ][::-1]

    result = run_analysis(telemetry)
    assert "predicted_power" in result
    assert 0 <= result["efficiency_score"] <= 100
    assert "anomaly" in result and "fault" in result
