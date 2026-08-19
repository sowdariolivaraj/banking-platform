# Smart Banking & Financial Management System — Backend Scaffold

FastAPI + PostgreSQL backend for the AI-Assisted Smart Banking project (Product 11).
This is a working starting point covering the core domains from the project brief —
you'll extend it, harden it, and connect the React frontend as the phases progress.

## Project phases → what's here

| Phase                        | Status in this scaffold |
|-------------------------------|--------------------------|
| Banking Workflow               | Core models + flow (customer → account → transaction) implemented |
| Customer Management             | Register/login, profile endpoints (`/api/v1/customers`) |
| Transaction Processing          | Deposit / withdraw / transfer with balance checks (`/api/v1/transactions`) |
| Loan Management                 | Application, rule-based credit scoring, EMI calc (`/api/v1/loans`) |
| Fraud Detection Dashboard       | Rule-based engine + alert list/review endpoints (`/api/v1/fraud-alerts`) |
| API Development                 | Done for this scaffold — FastAPI, OpenAPI docs auto-generated at `/docs` |
| Testing                         | Not yet — add pytest suite next (see "Next steps") |
| Deployment                      | Not yet — see "Next steps" |

## Setup

```bash
python3 -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # then edit DATABASE_URL / SECRET_KEY
# Make sure PostgreSQL is running and the database in DATABASE_URL exists, e.g.:
#   createdb banking_db

uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive Swagger UI, or `/redoc` for ReDoc.

## Project structure

```
app/
  core/
    config.py       # env-based settings (DB URL, JWT secret, fraud thresholds)
    database.py     # SQLAlchemy engine/session
    security.py     # password hashing + JWT auth
  models/           # SQLAlchemy ORM models (customer, account, transaction, loan, fraud_alert)
  schemas/          # Pydantic request/response schemas
  routers/          # API endpoints grouped by domain
  services/
    fraud_detection.py   # rule-based fraud engine
    credit_analysis.py   # risk scoring + EMI calculation
  main.py           # FastAPI app, router registration, CORS
```

## How auth works

1. `POST /api/v1/auth/register` → creates a customer.
2. `POST /api/v1/auth/login` → returns a JWT `access_token`.
3. Pass it as `Authorization: Bearer <token>` on subsequent requests.

## How fraud detection works (current rules)

Runs automatically on withdrawals and transfers (configurable in `.env`):
- **Large transaction**: amount ≥ `FRAUD_LARGE_TXN_AMOUNT` → flagged, severity HIGH.
- **Velocity check**: ≥ `FRAUD_VELOCITY_MAX_COUNT` transactions from the same account within
  `FRAUD_VELOCITY_WINDOW_MINUTES` → flagged, severity MEDIUM/CRITICAL.

Flagged transactions get `status = "flagged"` and a `FraudAlert` row, visible via
`GET /api/v1/fraud-alerts`. This is intentionally simple and explainable — a good
baseline to compare an ML model against later (e.g. isolation forest or logistic
regression on engineered features: transaction hour, amount z-score vs. account history,
device/IP if you add that, etc.).

## Next steps (recommended order)

1. **Alembic migrations** — replace `Base.metadata.create_all` (dev-only) with real migrations:
   `alembic init alembic`, then generate/apply migrations for each model change.
2. **Role-based access** — fraud dashboard and admin endpoints currently have no role
   check; add a `role` field to `Customer` (or a separate `StaffUser` model) and a
   `get_current_staff_user` dependency.
3. **Testing** — add `pytest` + `httpx` tests per router (the manual script used to
   validate this scaffold is a good starting template — ask me to convert it).
4. **Financial reporting endpoints** — aggregate views (monthly spend, account statements,
   loan portfolio summary) — good candidates for a `/api/v1/reports` router.
5. **React frontend** — connect to this API; CORS is already open for
   `localhost:3000` / `localhost:5173`.
6. **Deployment** — containerize with Docker + docker-compose (app + Postgres), or deploy
   to a platform like Render/Railway with a managed Postgres instance.

## Notes

- Money fields use `Numeric`/`Decimal`, not floats, to avoid rounding errors — keep
  this convention as you extend the schema.
- `SECRET_KEY` and `DATABASE_URL` in `.env.example` are placeholders — never commit
  real secrets.
