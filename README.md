# Backend System for Expense Tracker

FastAPI backend for tracking expenses and income, categorizing transactions, and exposing a dashboard summary API.

## Tech stack
- FastAPI + Uvicorn
- SQLAlchemy 2.x
- PostgreSQL (psycopg)
- Pydantic Settings
- JWT auth (`python-jose`) + password hashing (`bcrypt`)

## Setup
1. Create a virtual environment and install dependencies:
   - `python -m venv .venv`
   - `.\.venv\Scripts\activate` (Windows PowerShell)
   - `pip install -r requirements.txt`

2. Configure environment variables:
   - Copy `.env.example` to `.env`
   - Update `DB_URL` and `SECRET_KEY`

## Run
- `uvicorn main:app --reload`

Then open:
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Project structure
- `main.py` — FastAPI app entrypoint + router registration
- `app/api/v1/routers` — API routes (auth, expenses, income, categories, dashboard)
- `app/core` — settings, dependencies, security helpers
- `app/db` — DB session/base/init
- `app/models` — SQLAlchemy models
- `app/schemas` — Pydantic schemas
- `app/services` / `app/repositories` — business logic + data access

## Notes
- Do not commit `.env` (it contains secrets). Use `.env.example` for sharing config keys.

