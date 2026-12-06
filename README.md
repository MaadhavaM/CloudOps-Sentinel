# CloudOps Sentinel

**Cloud Monitoring & Operations Dashboard**

CloudOps Sentinel is a full-stack cloud-operations dashboard and REST API built with **FastAPI** and **React 19 + TypeScript + Vite**. It provides real-time polling health diagnostics, system status tracking, time-series performance charts, simulated AWS infrastructure fleet cards, and an active alerts feed.

> [!IMPORTANT]
> **Simulated Telemetry Disclosure:** All AWS infrastructure metrics (EC2, ECS, Lambda, RDS, ElastiCache) and active alarms are **synthetically generated demo data** (`is_simulated: true`). This application does **not** connect to live AWS CloudWatch, access AWS credentials, provision cloud infrastructure, or execute automated remediation.

---

## Project Architecture

CloudOps Sentinel follows a decoupled client–server architecture:

1. **Backend API (`backend/`, FastAPI + Python 3.12+):**
   - Modular package layout separating configuration (`app/core/config.py`), Pydantic v2 response schemas (`app/models/`), telemetry generation (`app/services/metrics_service.py`), and versioned API routes (`app/api/routes/`).
   - Exposes health (`/` and `/health`, supporting both `GET` and `HEAD` probes), system deployment status (`/api/v1/status`), and simulated cloud telemetry (`/api/v1/metrics`), plus interactive OpenAPI docs (`/docs`, `/redoc`).
   - Configurable CORS middleware supporting exact origins (`CORS_ORIGINS`) and regex origin matching (`CORS_ORIGIN_REGEX`) for production SPA deployments.

2. **Frontend Dashboard (`frontend/`, React 19 + TypeScript + Vite + Tailwind CSS v4):**
   - Polls `/health`, `/api/v1/status`, and `/api/v1/metrics` concurrently via Axios (`src/services/api.ts`) using `VITE_API_BASE_URL` with configurable auto-refresh intervals (`Off`, `5s`, `10s`, `30s`) and manual sync.
   - Renders modular dashboard panels: `Header`, `SimulationNotice`, `StatusCards`, `BackendHealth`, `MonitoringCharts` (Recharts), `InfrastructureOverview`, `DeploymentStatus`, and `AlertsFeed`.
   - Includes a `45s` request timeout and in-flight request guard to tolerate free-tier backend cold starts cleanly.

3. **Containerization & CI/CD:**
   - Multi-stage non-root Dockerfiles (`backend/Dockerfile`, `frontend/Dockerfile` with Nginx on port `8080`), `docker-compose.yml`, GitHub Actions CI (`.github/workflows/ci.yml`), and `Jenkinsfile`.
   - Deployment manifests for **Render** (`render.yaml`) and **Vercel** (`frontend/vercel.json`).

---

## Deployment Architecture Diagram

```mermaid
flowchart LR
    User["Evaluator / User Browser"] -->|"HTTPS (SPA + Static Assets)"| Vercel["Vercel CDN & Static Hosting\n(React 19 + Vite + Tailwind v4)"]
    Vercel -->|"HTTPS JSON API\n(VITE_API_BASE_URL + CORS)"| Render["Render Web Service\n(FastAPI + Uvicorn)"]
    Render -->|"GET /health, /api/v1/status, /api/v1/metrics"| Telemetry["MetricsService\n(Simulated Telemetry Engine)"]
    GitHub["GitHub Repository\n(sushmaboya/CloudOps-Sentinel)"] -->|"Auto-Deploy on Push"| Vercel
    GitHub -->|"Blueprint / Auto-Deploy"| Render
```

---

## Repository Structure

```text
CloudOps-Sentinel/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── router.py            # API v1 router composition
│   │   │   └── routes/
│   │   │       ├── health.py        # GET/HEAD / and /health
│   │   │       ├── status.py        # GET /api/v1/status
│   │   │       └── metrics.py       # GET /api/v1/metrics
│   │   ├── core/
│   │   │   └── config.py            # Pydantic Settings, CORS & regex parsing
│   │   ├── models/
│   │   │   ├── health.py            # Health & Root Pydantic schemas
│   │   │   ├── status.py            # Microservice & Deployment schemas
│   │   │   └── metrics.py           # Simulated Cloud Metrics schemas
│   │   ├── services/
│   │   │   └── metrics_service.py   # Telemetry & simulated cloud fleet service
│   │   └── main.py                  # FastAPI factory, CORS, exception handlers
│   ├── tests/
│   │   ├── conftest.py              # TestClient fixtures
│   │   ├── test_root.py             # GET / verification
│   │   ├── test_health.py           # GET/HEAD /health verification
│   │   ├── test_status.py           # GET /api/v1/status verification
│   │   ├── test_metrics.py          # GET /api/v1/metrics verification
│   │   └── test_cors.py             # CORS header & origin parsing verification
│   ├── .env.example
│   ├── Dockerfile
│   ├── pytest.ini
│   ├── requirements.txt
│   └── main.py                      # Uvicorn entry point
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── AlertsFeed.tsx               # Active simulated incidents feed
│   │   │   ├── BackendHealth.tsx            # Subsystem health & uptime diagnostics
│   │   │   ├── DeploymentStatus.tsx         # Release metadata & microservices
│   │   │   ├── Header.tsx                   # Branding, live status, auto-polling
│   │   │   ├── InfrastructureOverview.tsx   # Simulated EC2, ECS, Lambda, RDS fleet
│   │   │   ├── MonitoringCharts.tsx         # Recharts CPU, Memory & Traffic graphs
│   │   │   ├── SimulationNotice.tsx         # Explicit synthetic data disclosure
│   │   │   └── StatusCards.tsx              # High-level KPI status cards
│   │   ├── services/
│   │   │   └── api.ts                       # Axios client & error handler
│   │   ├── types/
│   │   │   └── api.ts                       # TypeScript schemas matching FastAPI
│   │   ├── App.tsx                          # Dashboard orchestrator & polling lifecycle
│   │   └── main.tsx                         # React 19 root
│   ├── .env.example
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── tsconfig.json
│   ├── vercel.json                  # Vercel SPA rewrite rules
│   └── vite.config.ts
├── .github/workflows/ci.yml         # GitHub Actions CI pipeline
├── ansible/                         # Preserved for future phase runbooks
├── monitoring/                      # Preserved for Prometheus/Grafana configs
├── nagios/                          # Preserved for Nagios integration
├── puppet/                          # Preserved for Puppet manifests
├── terraform/                       # Preserved for AWS IaC modules
├── docker-compose.yml               # Local containerized stack
├── Jenkinsfile                      # Jenkins declarative pipeline
├── render.yaml                      # Render Blueprint for backend deployment
├── requirements.txt                 # Root backend requirements mirror
└── README.md
```

---

## Backend API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET`, `HEAD` | `/` | Root greeting, API version, environment, and documentation link. |
| `GET`, `HEAD` | `/health` | System health check, uptime seconds, and internal subsystem latencies. |
| `GET` | `/api/v1/status` | Aggregate system operational state, release metadata, and microservice heartbeats. |
| `GET` | `/api/v1/metrics` | Explicitly labeled simulated cloud metrics (`EC2`, `ECS`, `Lambda`, `RDS`, `ElastiCache`), time-series history, and active simulated alerts. |
| `GET` | `/docs` | Interactive Swagger / OpenAPI documentation UI. |
| `GET` | `/redoc` | ReDoc API documentation UI. |

---

## Environment Variables

### Backend (`backend/.env.example`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PROJECT_NAME` | `CloudOps Sentinel` | Service title shown in OpenAPI and `/health`. |
| `VERSION` | `1.0.0` | Application semantic version. |
| `ENVIRONMENT` | `development` | Runtime environment (`development`, `staging`, `production`). |
| `DEBUG` | `false` | Enables error `details` and Uvicorn auto-reload when `true`. |
| `HOST` | `0.0.0.0` | Bind host address. |
| `PORT` | `8000` | Listen port (automatically set by Render via `$PORT`). |
| `CORS_ORIGINS` | Local dev/preview ports | Comma-separated list or JSON array of allowed frontend origins (no trailing slashes). |
| `CORS_ORIGIN_REGEX` | `None` | Optional regex for dynamic preview origins (e.g. `^https://cloudops-sentinel.*\.vercel\.app$`). |
| `IS_SIMULATED` | `true` | Marks telemetry payloads as simulated. |
| `SIMULATION_REGION` | `us-east-1` | Simulated cloud region label. |
| `RELEASE_TAG` | `None` | Optional override for `deployment.release_tag` in `/api/v1/status`. |
| `COMMIT_SHA` | `None` | Optional override for `deployment.commit_sha` (falls back to `RENDER_GIT_COMMIT`). |
| `GIT_BRANCH` | `None` | Optional override for `deployment.branch` (falls back to `RENDER_GIT_BRANCH`). |

### Frontend (`frontend/.env.example`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Base URL of the FastAPI backend (must be set to the HTTPS Render backend URL in Vercel production). |

---

## Local Setup & Verification

### Prerequisites
- Python 3.12+
- Node.js 22+ and npm
- Docker Desktop (optional, only for `docker compose`)

### 1. Backend Setup & Tests

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt
Copy-Item .env.example .env   # or: cp .env.example .env
pytest -v
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Verify locally:
- Root: `http://localhost:8000/`
- Health: `http://localhost:8000/health`
- Status: `http://localhost:8000/api/v1/status`
- Metrics: `http://localhost:8000/api/v1/metrics`
- Swagger UI: `http://localhost:8000/docs`

### 2. Frontend Setup & Validation

```bash
cd frontend
npm ci
Copy-Item .env.example .env   # or: cp .env.example .env
npm run typecheck
npm run lint
npm run build
npm run dev
```

Open `http://localhost:5173/` (or `npm run preview` on `http://localhost:4173/`).

### 3. Docker Compose (Local Containers)

```bash
docker compose up --build
```

- Dashboard: `http://localhost:3000/`
- Backend API: `http://localhost:8000/`

---

## Production Deployment Guide (Render + Vercel)

### Step 1: Deploy Backend on Render (Free Tier)

This repository includes [`render.yaml`](render.yaml) for one-click Blueprint deployment, or you can configure a Web Service manually:

- **Service Type:** Web Service
- **Repository:** `https://github.com/sushmaboya/CloudOps-Sentinel`
- **Branch:** `main`
- **Root Directory:** `backend`
- **Runtime:** Python 3 (`PYTHON_VERSION=3.12.7`)
- **Build Command:** `pip install --upgrade pip && pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Environment Variables:**
  - `ENVIRONMENT` = `production`
  - `DEBUG` = `false`
  - `IS_SIMULATED` = `true`
  - `SIMULATION_REGION` = `us-east-1`
  - `CORS_ORIGINS` = `https://<your-vercel-domain>.vercel.app` (no trailing slash)
  - `CORS_ORIGIN_REGEX` = `^https://cloudops-sentinel.*\.vercel\.app$`

Verify your deployed backend before deploying the frontend:
- `https://<your-render-service>.onrender.com/health`
- `https://<your-render-service>.onrender.com/api/v1/status`
- `https://<your-render-service>.onrender.com/api/v1/metrics`

### Step 2: Deploy Frontend on Vercel (Free Tier)

1. Import `https://github.com/sushmaboya/CloudOps-Sentinel` into Vercel.
2. Configure Project Settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add Environment Variable (Production & Preview):
   - `VITE_API_BASE_URL` = `https://<your-render-service>.onrender.com` *(no trailing slash)*
4. Deploy and copy the assigned production URL (e.g. `https://cloudops-sentinel.vercel.app`).
5. Update `CORS_ORIGINS` on Render to include your exact Vercel production URL and redeploy/apply if needed.

---

## Known Limitations

1. **Simulated Cloud Telemetry:** All EC2, ECS, Lambda, RDS, ElastiCache, and alert payloads are generated deterministically/sinusoidally by `MetricsService` (`is_simulated: true`) and do not read live AWS CloudWatch metrics or boto3 APIs.
2. **Legacy IaC/Ops Directories:** `ansible/`, `monitoring/`, `nagios/`, `puppet/`, and `terraform/` are preserved in the repository for future phases and are not executed by the web application.
3. **Free-Tier Cold Starts:** Render's free web service tier spins down after 15 minutes of inactivity and can take 30–45 seconds on the first request. Pre-warm `/health` 1 minute before the live demonstration.
4. **No Persistent Database or Auth:** Telemetry history is computed on demand per request and no user authentication is required for this demo dashboard.

---

## Live Demo Walkthrough (5–7 Minutes)

1. **Pre-Demo Warmup (30s before presenting):** Open `https://<your-render-service>.onrender.com/health` in a tab so the Render free-tier container is awake.
2. **Introduction & Architecture (1 min):**
   - Open the live Vercel dashboard URL.
   - Point out the **Header** (`Backend: Healthy`, polling selector, `Sync` button) and the **Phase 1 Simulated Telemetry Notice** banner, transparently stating that cloud fleet telemetry is simulated while backend-to-frontend communication is live.
3. **Health & KPIs (1.5 min):**
   - Show the 4 **StatusCards** (Fleet CPU, Memory & Disk, API Throughput & p95 latency, System State & Incidents).
   - Walk through **Backend Health & Core Subsystems** showing live uptime from Render, `ENVIRONMENT: production`, and the 4 subsystem latency checks.
4. **Telemetry Charts & Infrastructure Fleet (1.5 min):**
   - Hover over the **Recharts** AreaChart (CPU & Memory) and LineChart (Throughput & Latency) to demonstrate interactive tooltips over the 60-minute series.
   - Review the **Cloud Infrastructure Overview** cards (EC2, ECS, Lambda, RDS PostgreSQL, ElastiCache Redis).
5. **Deployment Status, Alerts & Live Polling (1.5 min):**
   - Show **Deployment & Pipeline Status** and microservice heartbeats, then **Cloud Alarms & Active Events** (`ALT-SIM-001`, `ALT-SIM-002`).
   - Change polling interval to `5s` or click **Sync** to show live updates and uptime incrementing, then refresh the browser page to confirm SPA routing and clean reload.
   - Click **Swagger API Docs** in the footer to open `/docs` on the live Render backend and test `GET /api/v1/metrics` live.

---

## Final Submission Checklist

- [x] Backend FastAPI endpoints (`/`, `/health`, `/api/v1/status`, `/api/v1/metrics`, `/docs`) verified
- [x] Backend pytest suite passing (`7 passed`)
- [x] Frontend TypeScript check (`npm run typecheck`), Oxlint (`npm run lint`), and Vite build (`npm run build`) passing with 0 errors/warnings
- [x] Production `CORS_ORIGINS` / `CORS_ORIGIN_REGEX` and `VITE_API_BASE_URL` configurable with zero hardcoded `localhost` links in production UI
- [x] `render.yaml` and `frontend/vercel.json` added for Render + Vercel deployment
- [x] Simulated telemetry accurately disclosed in UI, API payloads, and README
- [ ] Push latest commit to GitHub `main` branch
- [ ] Deploy backend on Render and verify `/health`
- [ ] Deploy frontend on Vercel with `VITE_API_BASE_URL` and verify live dashboard
