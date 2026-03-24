from __future__ import annotations

import logging
import math
import random
import threading
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import func

from ..extensions import db
from ..models import Plant, TelemetryLog

logger = logging.getLogger(__name__)


@dataclass
class PlantState:
    last_ts: datetime


class TelemetrySimulator:
    def __init__(self, interval_sec: float = 60.0, batch_size: int = 5):
        self.interval_sec = interval_sec
        self.batch_size = batch_size
        self._active: dict[int, PlantState] = {}
        self._lock = threading.Lock()
        self._thread = None
        self._stop_event = threading.Event()

    @property
    def active_registry(self) -> dict[int, str]:
        with self._lock:
            return {pid: state.last_ts.isoformat() for pid, state in self._active.items()}

    def start(self, app):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()

        def run_loop():
            with app.app_context():
                self.resume_existing_plants()
                logger.info("Telemetry simulator started with %d plants", len(self._active))
                while not self._stop_event.is_set():
                    try:
                        self._generate_cycle()
                    except Exception as exc:  # noqa: BLE001
                        logger.exception("Simulator cycle failed: %s", exc)
                    time.sleep(self.interval_sec)

        self._thread = threading.Thread(target=run_loop, daemon=True, name="telemetry-simulator")
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)

    def resume_existing_plants(self):
        for plant in Plant.query.all():
            self.register_plant(plant.id)

    def register_plant(self, plant_id: int):
        with self._lock:
            if plant_id in self._active:
                return
        max_ts = db.session.query(func.max(TelemetryLog.timestamp)).filter_by(plant_id=plant_id).scalar()
        state = PlantState(last_ts=max_ts or datetime.utcnow() - timedelta(minutes=1))
        with self._lock:
            self._active[plant_id] = state
        logger.info("Simulation started for plant_id=%s", plant_id)

    def unregister_plant(self, plant_id: int):
        with self._lock:
            if plant_id in self._active:
                del self._active[plant_id]
        logger.info("Simulation stopped for plant_id=%s", plant_id)

    def seed_24h(self, plant_id: int):
        now = datetime.utcnow().replace(second=0, microsecond=0)
        rows = []
        for i in range(24 * 12):
            ts = now - timedelta(minutes=5 * (24 * 12 - i))
            rows.append(self._row(plant_id, ts))
        db.session.bulk_save_objects(rows)
        db.session.commit()
        self.register_plant(plant_id)

    def _generate_cycle(self):
        with self._lock:
            plant_states = dict(self._active)
        if not plant_states:
            return

        inserts = defaultdict(list)
        for plant_id, state in plant_states.items():
            next_ts = state.last_ts
            for _ in range(self.batch_size):
                next_ts = next_ts + timedelta(minutes=1)
                if next_ts > datetime.utcnow():
                    break
                inserts[plant_id].append(self._row(plant_id, next_ts))
            with self._lock:
                if plant_id in self._active and inserts[plant_id]:
                    self._active[plant_id].last_ts = inserts[plant_id][-1].timestamp

        flat = [x for rows in inserts.values() for x in rows]
        if flat:
            db.session.bulk_save_objects(flat)
            db.session.commit()

    def _row(self, plant_id: int, ts: datetime) -> TelemetryLog:
        hour = ts.hour + ts.minute / 60
        daylight = max(0.0, math.sin((hour - 6) * math.pi / 12))
        irradiance = max(0, daylight * 1000 + random.uniform(-40, 40))
        temperature = 19 + 13 * daylight + random.uniform(-1.5, 1.5)
        voltage = 540 + 35 * daylight + random.uniform(-8, 8)
        current = max(0, 110 * daylight + random.uniform(-4, 4))
        power = max(0, (voltage * current) / 1000)
        efficiency = 0 if irradiance < 1 else min(99, max(35, 88 - ((temperature - 25) * 0.6) + random.uniform(-2, 2)))

        return TelemetryLog(
            plant_id=plant_id,
            timestamp=ts,
            voltage=round(voltage, 2),
            current=round(current, 2),
            power=round(power, 2),
            irradiance=round(irradiance, 2),
            temperature=round(temperature, 2),
            efficiency=round(efficiency, 2),
            source="simulator",
        )


simulator = TelemetrySimulator()
