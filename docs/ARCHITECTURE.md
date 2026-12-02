# Architecture and engineering decisions

## Request path

```mermaid
flowchart TD
  U[Browser: React + Vite] -->|Same-origin /api| A[FastAPI]
  A --> B[Session / membership authorization]
  B --> D[Data ingestion and transaction validation]
  B --> K[KPI and analytics functions]
  B --> F[Forecast / churn pipelines]
  B --> I[Insights / local assistant / scenarios]
  B --> R[Report generation]
  D --> S[(SQLAlchemy: SQLite or PostgreSQL)]
  K --> S
  F --> S
  I --> K
  I -. optional aggregate evidence .-> L[OpenAI API]
  R --> K
```

## Data model

- `users`: account and Argon2 password hash. Demo account has no reusable password.
- `organizations`, `members`: tenant identity and owner/analyst/viewer membership.
- `sessions`: only hashed opaque tokens, with 12-hour expiry. The client holds the token in sessionStorage and sends it in Authorization; logout revokes that token.
- `sales`: one row per unique (organization, order reference, product). Integer paise for prices/costs. Same product in multiple separate lines of one order should be consolidated before importing.
- `imports`: draft file rows + mappings, then compact receipt after commit; scoped to tenant. Rejects invalid rows, skips duplicate keys, commits transactionally.
- `inventory`: product + branch inventory snapshots and lead days.
- `model_runs`: forecast metadata and scores (not a persisted estimator registry).
- `audit_logs`: workspace activity. `workspace_invites`: hash of single-use invitation code and expiry.

## ML

Sales forecast aggregates daily net revenue, fills missing calendar days with zero and uses weekly seasonal naive and Ridge autoregression (trend, weekly cycles, lags and trailing average). Compare on the final 14–28 days using recursive multi-step prediction and MAE, RMSE, WAPE. Choose the lower MAE and refit on all data; the reported holdout score is model-selection evidence, not an independent final test. For production, use rolling-origin backtesting and an untouched final test. Error bands use holdout absolute errors and are not calibrated intervals. Model history stores evaluation metadata.

Customer inactivity uses 90-day recency/frequency/monetary features at historical anchors, labels no purchase in the following 60 days, trains on older snapshots and validates on a later snapshot. Logistic regression is refit on all labeled snapshots for current scores; scores are not calibrated. The model refuses insufficient history or a one-class holdout. Segmentation is a separate deterministic rule-based feature.

Inventory is a simple 30-day run-rate × lead time, with stock shortfall calculation; not the ML forecast for each product. Anomaly flag uses the latest day compared with the preceding 28 days. The assistant uses controlled functions; it never gives an LLM direct SQL access. Scenario math assumes independent input changes.

## API map

| Feature | API |
|---|---|
| Health | GET `/api/health` |
| Authentication | POST `/api/auth/register`, `/login`, `/demo`, `/logout`; GET `/api/auth/me` (auth prefix for all) |
| Analytics | GET `/api/dashboard?start=&end=&branch=&category=` |
| Transactions | GET/POST `/api/transactions` |
| Imports | GET `/api/imports`, POST `/api/imports/upload`, `/api/imports/{id}/validate`, `/api/imports/{id}/commit` |
| Forecast | GET `/api/forecast?horizon=30`, `/api/models` |
| Customers | GET `/api/customers`, `/api/churn` |
| Stock | GET/POST `/api/inventory` |
| Insights | GET `/api/insights` |
| Assistant | POST `/api/chat` |
| Scenario | POST `/api/simulate` |
| Exports | GET `/api/reports/{pdf|xlsx|csv}` |
| Team | GET `/api/team`, POST `/api/team/invite` |
| Workspaces | GET `/api/workspaces`, POST `/api/workspaces/join`, `/api/workspaces/switch` |
| Audit | GET `/api/audit` |

The current backend is intentionally a compact modular monolith organized by function in `app.py`, with synchronous request-time analytics and training. A larger application should split routers, repositories, services and ML functions into modules; add migrations, durable task queues with Celery/Redis, object storage, SQL aggregates/caching, pagination where needed, model artifacts/versioning and monitoring. The front end uses native SVG charts and an interactive perspective-projected canvas instead of a heavy chart/3D dependency. Docker compose provides a PostgreSQL topology, while local SQLite reduces setup friction.

## Deployment/hardening checklist

- Use TLS, hardened secure cookies or robust token lifecycle, rate limits, restrictive CSP, validated proxy headers, secret management, and monitoring.
- Set strong database credentials; apply schema migrations; enable backups and test restore; restrict database network access.
- Add robust import retention/deletion, job quotas and queued processing, model monitoring, data privacy controls, account recovery and verification, invite revocation and membership administration.
- Test large files, concurrency, PostgreSQL behavior, browser navigation, keyboard accessibility, mobile rendering, and production builds. Do not assume performance or security certification.
