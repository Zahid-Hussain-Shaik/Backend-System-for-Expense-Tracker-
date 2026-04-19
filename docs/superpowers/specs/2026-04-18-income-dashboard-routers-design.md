# Income + Dashboard Routers (FastAPI) — Design Spec

Date: 2026-04-18

## Goal

Fix the app startup mismatch where `main.py` includes routers that don't exist yet by implementing:

- `app.api.v1.routers.income`
- `app.api.v1.routers.dashboard`

These must match the existing conventions in `app/api/v1/routers/expenses.py` and existing service/repository patterns.

## Non-Goals

- Adding per-category breakdowns, charts, or trends.
- Changing database schema.
- Refactoring existing expense/income service/repo logic beyond what is required for correctness.

## API Endpoints

### Income Router (`/income`, tag: "Income")

Mirror the shape and query patterns used by `expenses.py`.

- `POST /income/`
  - Body: `IncomeCreate`
  - Response: `IncomeResponse`
  - Creates an income for the authenticated user
  - Validates category accessibility via `IncomeService.create_user_income`

- `GET /income/`
  - Query params:
    - `skip` (int, default 0, `ge=0`)
    - `limit` (int, default 100, `gt=0`, `le=100`)
    - `start_date` (datetime, optional)
    - `end_date` (datetime, optional)
    - `category_id` (int, optional)
    - `keyword` (str, optional)
  - Response: `List[IncomeResponse]`
  - Behavior:
    - If any of `start_date/end_date/category_id/keyword` is provided, call `IncomeService.search_and_filter_user_incomes(...)`
    - Else call `IncomeService.get_all_user_incomes(...)`

- `GET /income/{income_id}`
  - Response: `IncomeResponse`
  - Returns single income if owned by user, else 404

- `PUT /income/{income_id}`
  - Body: `IncomeUpdate`
  - Response: `IncomeResponse`
  - Updates fields; if `category_id` is present, validate category accessibility

- `DELETE /income/{income_id}`
  - Response code: 204
  - Deletes if owned by user, else 404

Dependencies:

- `db: Session = Depends(get_db)`
- `current_user: User = Depends(get_current_user)`

### Dashboard Router (`/dashboard`, tag: "Dashboard")

- `GET /dashboard/`
  - Query params:
    - `start_date` (datetime, optional)
    - `end_date` (datetime, optional)
  - Response model: `DashboardSummaryResponse`
  - Behavior:
    - Compute totals for authenticated user:
      - `total_income`: sum of `Income.amount` in optional date range
      - `total_expense`: sum of `Expense.amount` in optional date range
      - `net`: `total_income - total_expense`
    - If there are no rows, treat sums as 0.0

Implementation:

- `app/services/dashboard.py` with `DashboardService.get_summary(...)`
- `app/schemas/dashboard.py` with `DashboardSummaryResponse`
- Uses SQLAlchemy aggregation (`func.sum`) against `Income` and `Expense` models.

## Compatibility & Constraints

- Must preserve existing router include lines in `main.py`:
  - `from app.api.v1.routers import auth, expenses, income, categories, dashboard`
- Must keep router style consistent with existing routers (`expenses.py`, `categories.py`, `auth.py`).
- No git commit step is possible in this workspace unless a `.git` repo is added later.

## Acceptance Criteria

- Importing `main.app` succeeds (no missing module errors).
- `GET /income/` matches the same filtering behavior pattern as `GET /expenses/`.
- `GET /dashboard/` returns correct totals and net for the authenticated user.

