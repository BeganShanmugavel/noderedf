# Industrial Solar Monitoring (Flask + MySQL + React/Vite)

A production-style, neon-themed industrial monitoring platform with admin/user access control, autonomous multi-plant telemetry simulation, AI analysis, CSV ingestion, and strict data lifecycle enforcement.

## What is new (high-level industrial feature)
### Operations Command Center
A dedicated **Operations Command Center** layer is included to emulate enterprise SCADA-style oversight:
- Grid Stability Index
- Inverter Health Index
- Thermal Risk classification
- AI confidence score
- Auto/manual maintenance work-order creation

This feature helps translate telemetry into actionable plant operations decisions.

## Core capabilities
- JWT auth with role protection (`admin` and `user`)
- Standby credentials always available:
  - `admin@solar.local / Admin@123`
  - `user@solar.local / User@123`
- Admin registration of user + plant auto-triggers:
  - 24-hour telemetry seeding
  - dynamic plant enrollment into simulator
  - immediate analysis preview
- Continuous global multi-plant simulator (internal, no MQTT/Node-RED needed)
- CSV telemetry ingestion with immediate preview analysis
- Dashboard payload includes latest telemetry + AI diagnostics + weather interpretation + alerts + platform metadata + plant profile
- Safe dashboard fallback demo telemetry for empty datasets
- Strict non-admin cascade deletion + protected admin account
- Neon, responsive, professional admin/user UI

## Technology stack
- Backend: Flask + SQLAlchemy + MySQL
- Frontend: React + Vite
- Auth: JWT (HS256)
- AI: LSTM-like sequence forecast + anomaly/fault/risk scoring

## Repository structure
- `backend/` API, models, services, tests
- `frontend/` modular React UI (pages, components, hooks, context, styles)
- `schema.sql` DB schema (includes CASCADE foreign keys)
- `.env.example` environment variables
- `docs/sample_telemetry.csv` sample upload format

## Setup

### 1) MySQL schema
```bash
mysql -u root -p < schema.sql
```

### 2) Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
python run.py
```

### 3) Frontend
```bash
cd frontend
npm install
cp ../.env.example .env
npm run dev
```

## API overview
### Auth
- `POST /api/auth/login`
- `GET /api/me`

### Admin
- `POST /api/admin/users`
- `GET /api/admin/users`
- `DELETE /api/admin/users/:id`
- `POST /api/admin/plants/:plant_id/upload-csv`
- `POST /api/admin/plants/:plant_id/work-orders`

### User/Admin shared
- `GET /api/plants/:plant_id/dashboard`
- `GET /api/plants/:plant_id/operations-center`
- `GET /api/plants/:plant_id/work-orders`

## Example CSV format
See: `docs/sample_telemetry.csv`

## Validation commands
```bash
cd backend && python -m compileall app
cd backend && pytest -q
```

## Environment variables
See `.env.example`.
