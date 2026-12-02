# BusinessIQ — Decision intelligence

An end-to-end retail analytics portfolio application with a custom interactive 3D canvas landing scene, responsive React/Vite interface, Python FastAPI API, SQLAlchemy database and genuine machine-learning pipelines. Designed as a modular MVP, not a certified production SaaS.

## 1. Quick start (Windows + VS Code)

### Start again after dependencies are installed

Open two PowerShell terminals. Leave both running while using the app.

Backend:

```powershell
cd E:\BusinessIQ\backend
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --port 8000
```

Frontend:

```powershell
cd E:\BusinessIQ\frontend
npm.cmd run dev
```

Open http://127.0.0.1:5173. Stop each server with **Ctrl+C** in its terminal. The existing virtual environment uses the installed Python interpreter, so activation is not needed.

### First-time setup

Install Node.js 22 LTS, Python 3.12, and VS Code. Internet access is needed for npm and pip dependency installation. Extract the ZIP, open the **BusinessIQ** folder (the one containing `frontend`, `backend` and `README.md`) in VS Code, then open two terminals.

**Terminal 1 — backend** (PowerShell):

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --reload --port 8000
```

The explicit Python executable avoids PowerShell virtual environment activation policy issues. Leave this terminal running. Open http://127.0.0.1:8000/api/health and look for `{"status":"ok"}`. Swagger docs: http://127.0.0.1:8000/docs.

**Terminal 2 — frontend** (from the root folder):

```powershell
cd frontend
npm install
npm run dev
```

If PowerShell blocks `npm.ps1`, use `npm.cmd install` and `npm.cmd run dev` instead. Leave this terminal running. Open **http://localhost:5173**. Vite forwards `/api` requests to the backend; no CORS configuration or API key is needed for the local demo.

Click **Launch interactive demo**. A new isolated workspace is populated with 420 days of generated retail sales, stock and customer records. It is clearly labeled synthetic. All analytics are then calculated from stored records, not hardcoded dashboard numbers. Alternatively choose **Create workspace** to start with an empty database and import your data.

Optional shortcut: run `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1` from the root (this applies only to the launched PowerShell process). The script creates a virtual environment and launches two terminals; if npm installation fails use the manual commands. For macOS/Linux: `bash start-unix.sh` from the root, with Python 3.12 and Node 22 installed.

## 2. Walkthrough

1. Explore the animated 3D hero. Move the pointer across the scene to change perspective. The scene uses projected 3D geometry and Canvas 2D, with no WebGL/Three.js dependency. Reduced-motion preferences are respected for automatic animation.
2. Launch the demo; inspect the Overview. Change date, branch and category filters and watch totals and chart series update. Use the light/dark toggle.
3. Open Data management. Choose `datasets/sample_sales.csv` to test column mapping, preview, validation and commit. Or create a blank workspace and use `datasets/forecast_sample.csv` for a longer history. The smaller sample alone is insufficient for forecasting.
4. Review transactions, search and paginate. Add an individual transaction using the manual form. Required source fields: ISO date, order ID, product, quantity, unit price. Cost defaults to zero if missing, so profit is incomplete in that case. See `docs/WALKTHROUGH.md` for data semantics.
5. Open Sales & financials, Products & branches, Customers and Inventory. Customer segments use simple purchasing rules; the separate churn analysis trains logistic regression and reports holdout performance. Inventory planning estimates lead-time demand from the last 30 days, not a supply-chain optimizer.
6. Open Forecasting, choose 7, 30 or 90 days, click Run forecast. The backend compares a weekly seasonal-naive baseline with Ridge autoregression on a chronological holdout, selects by MAE, refits using all history, and plots future values. The shaded band is an empirical error range, not a calibrated confidence interval. The selected branch/category from the dashboard is applied; the dashboard date range is deliberately not applied.
7. Open Decision center for revenue movement, product concentration, gross margin and statistical anomalies when triggered. Each insight shows evidence and a proposed review action.
8. Ask the AI assistant about revenue, products, branches, forecasts or recommendations. Local mode uses deterministic analytics tools and works offline after dependencies are installed. Optional LLM integration is explained below.
9. Open What-if lab and adjust price, volume and cost. Calculate the scenario to compare baseline and hypothetical results. No causal or elasticity claim is made.
10. Open Reports, select filters and export PDF, XLSX or CSV. Review the Workspace settings activity log. In a registered workspace, owners can create single-use invite codes for analysts/viewers. A teammate registers an account, opens settings and joins using the code. Switch between workspaces from settings.

## 3. Optional PostgreSQL and Docker

Default local storage is `backend/businessiq.db` (SQLite), created automatically. It persists after restarting the server. Delete it only if you intentionally want to erase local data, with the server stopped. A PostgreSQL connection can be configured with `DATABASE_URL` before starting the backend.

With Docker Desktop running, from the project root:

```powershell
docker compose up --build
```

Open http://localhost:8080. This starts PostgreSQL 16, FastAPI and Nginx serving the compiled Vite frontend. The PostgreSQL volume is persistent. `docker compose down` stops containers; do not add `-v` unless you want to erase the database. The included default password and localhost binding are for development only. The Docker/PostgreSQL configuration has not been executed in the authoring environment.

For a manual PostgreSQL installation, set the environment variable before running Uvicorn:

```powershell
$env:DATABASE_URL = 'postgresql+psycopg://businessiq:YOUR_PASSWORD@localhost:5432/businessiq'
```

Create the user/database beforehand. Tables are created automatically; production schema changes should use migrations. Do not commit credentials.

## 4. Optional AI provider

The default assistant is local and rule/intent based, not a generative model. To enable actual OpenAI-generated wording, set the following variables in the **backend terminal** before starting Uvicorn. Use an available model identifier from your API account and keep your key private. An API account may incur usage charges independently from ChatGPT.

```powershell
$env:OPENAI_API_KEY = 'YOUR_API_KEY'
$env:OPENAI_MODEL = 'YOUR_AVAILABLE_MODEL_ID'
```

Restart the backend. Only the question and computed aggregate evidence are sent to the provider, not raw customer tables. However, product/branch labels may be sensitive and the user's question can contain personal information, so use non-sensitive data or obtain appropriate permission. The app displays its active assistant mode and supporting evidence. Provider errors fall back to local answers. External LLM calls are not verified in the authoring environment. `.env.example` is a reference, not auto-loaded by the local Python process; use environment variables directly.

## 5. Build and test

```powershell
# From frontend
npm run build
npm run preview
```

Preview expects the backend running on port 8000. To run API tests, open the backend directory:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The tests use a temporary isolated SQLite database. They cover the demo, KPI reconciliation, filtering, import validation and duplication, cross-tenant isolation, authentication, exports, inventory, simulation, churn and viewer permissions. See `docs/VERIFICATION.md` for actual authoring checks and remaining verification steps.

## 6. Deploy frontend to Vercel and API to Render

The backend is hosted at **https://businessiq-ts8j.onrender.com**. Its `/api/health` endpoint responded successfully during setup. The Vercel frontend has not been deployed yet.

### Deploy the frontend

1. Import `Sathwik12345678/businessiq` from GitHub into Vercel.
2. Set **Root Directory** to `frontend`, **Framework Preset** to Vite, **Build Command** to `npm run build`, and **Output Directory** to `dist`.
3. Deploy. No frontend API environment variable is required: `frontend/vercel.json` forwards `/api/*` to `https://businessiq-ts8j.onrender.com/api/*`.
4. Open `https://YOUR-VERCEL-SITE/api/health`. It must return `{"status":"ok"}`. Then launch the demo and check a report download.

Vercel builds deliberately use same-origin `/api` requests, even if an old `VITE_API_BASE_URL` variable is present. This also supports preview domains without opening CORS to every website. Auth headers, query parameters, file uploads and report downloads use the same route. API responses are marked `no-store` so personal workspace results are not cached.

If you leave the Vercel root at the repository root, the top-level `vercel.json` also includes the frontend install/build commands and the same API rewrite. Prefer the `frontend` root setup above. If the backend address changes, update the destination in both Vercel configuration files and redeploy.

### Render settings

Your existing service uses **Docker**. Keep `backend` as the root and use its Dockerfile. The updated Docker command listens on Render's `$PORT` (falling back to 8000 for local Docker Compose). `/` now supports GET and HEAD, and the health check is `/api/health`.

For persistent hosted data, create Render PostgreSQL in the same region and set **DATABASE_URL** to its internal connection URL. The app normalizes the URL to the installed psycopg driver. A new PostgreSQL database starts empty; local or previous SQLite data is not migrated automatically. SQLite inside the default Render container does not provide durable storage across redeploys.

The included `render.yaml` remains an alternative **native Python** deployment recipe. It does not change the runtime of an existing Docker service. Do not create a second service unless you intend to do so. In a native Python service use `pip install -r requirements.txt` and `uvicorn app:app --host 0.0.0.0 --port $PORT`.

### Other hosts and local development

Local `npm.cmd run dev` still proxies `/api` to `http://127.0.0.1:8000`. For a non-Vercel frontend you can set `VITE_API_BASE_URL` to a backend origin; set `CORS_ORIGINS` on that backend to the exact frontend origin. Multiple origins can be comma-separated. The Vercel proxy does not require this cross-origin setup.

Optional `OPENAI_API_KEY` and `OPENAI_MODEL` belong only on the backend. Do not put credentials into frontend variables or source control.

## 7. Files

```
BusinessIQ/
  frontend/            React source, Vite configuration, styles, sample CSV
    src/main.jsx       Landing, routing, charts, modules, API client
    src/styles.css     Responsive design system and animation
  backend/             FastAPI, SQLAlchemy, ML, reports, auth
    app.py             API implementation and domain functions
    tests/test_app.py  Integration tests
  datasets/            Small and longer synthetic CSV datasets
  docs/                Architecture, user walkthrough, verification
  compose.yaml         PostgreSQL + API + Nginx frontend
  start-windows.ps1    Windows convenience launcher
  start-unix.sh        macOS/Linux convenience launcher
```

## 8. Scope and next steps

The implemented MVP covers the core requested data management, KPI dashboards, visualization, trend analytics, predictions, exports/filtering, login and database integration, plus decision support, what-if modeling, customer risk, basic inventory and team invitations. Not all proposed enterprise architecture components are implemented. Redis/Celery, queued imports/training, dedicated S3 storage, recurring alerts, email verification/password recovery, migrations, model artifact registry, external data connectors, advanced inventory optimization, operating-expense accounting and AWS infrastructure are next-phase work. No formal accessibility/security/load audit, PostgreSQL/Docker deployment or external AI provider test has been completed. Do not use real sensitive business data or deploy publicly without hardening, HTTPS, rate limits, monitoring, backup/retention policies and independent review.
