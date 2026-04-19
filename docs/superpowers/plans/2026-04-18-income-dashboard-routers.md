# Income + Dashboard Routers Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add missing `income` and `dashboard` FastAPI routers so `main.py` imports work and endpoints are available.

**Architecture:** Implement `income` router by mirroring `expenses` router patterns and calling existing `IncomeService`. Implement `dashboard` as a thin router backed by a small `DashboardService` that aggregates totals from `Income` and `Expense` models with optional date filtering.

**Tech Stack:** FastAPI, SQLAlchemy ORM, Pydantic

---

## File Map (Units & Responsibilities)

- Create: `app/api/v1/routers/income.py` — Income CRUD + list/search endpoints (mirrors `expenses.py`)
- Create: `app/api/v1/routers/dashboard.py` — Dashboard summary endpoint
- Create: `app/schemas/dashboard.py` — `DashboardSummaryResponse` model
- Create: `app/services/dashboard.py` — `DashboardService.get_summary()` aggregation logic

## Task 1: Add Income Router

**Files:**
- Create: `app/api/v1/routers/income.py`

- [ ] **Step 1: Create router file mirroring expenses patterns**

```python
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.schemas.income import IncomeCreate, IncomeUpdate, IncomeResponse
from app.services.income import IncomeService
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=IncomeResponse, status_code=status.HTTP_201_CREATED)
def create_income(
    income_create: IncomeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    income_service = IncomeService(db)
    return income_service.create_user_income(income_create, current_user)


@router.get("/", response_model=List[IncomeResponse])
def get_incomes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, gt=0, le=100),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    category_id: Optional[int] = Query(None),
    keyword: Optional[str] = Query(None),
):
    income_service = IncomeService(db)
    if any([start_date, end_date, category_id, keyword]):
        return income_service.search_and_filter_user_incomes(
            current_user,
            start_date,
            end_date,
            category_id,
            keyword,
            skip,
            limit,
        )
    return income_service.get_all_user_incomes(current_user, skip, limit)


@router.get("/{income_id}", response_model=IncomeResponse)
def get_income(
    income_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    income_service = IncomeService(db)
    return income_service.get_user_income(income_id, current_user)


@router.put("/{income_id}", response_model=IncomeResponse)
def update_income(
    income_id: int,
    income_update: IncomeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    income_service = IncomeService(db)
    return income_service.update_user_income(income_id, income_update, current_user)


@router.delete("/{income_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_income(
    income_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    income_service = IncomeService(db)
    income_service.delete_user_income(income_id, current_user)
    return {"message": "Income deleted successfully"}
```

- [ ] **Step 2: Sanity import**

Run: `python -c "from app.api.v1.routers import income; print(income.router)"`  
Expected: prints an `APIRouter(...)` repr without ImportError.

## Task 2: Add Dashboard Schema + Service

**Files:**
- Create: `app/schemas/dashboard.py`
- Create: `app/services/dashboard.py`

- [ ] **Step 1: Create dashboard response schema**

```python
from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    total_income: float
    total_expense: float
    net: float
```

- [ ] **Step 2: Implement dashboard aggregation service**

```python
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.expense import Expense
from app.models.income import Income
from app.models.user import User
from app.schemas.dashboard import DashboardSummaryResponse


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_summary(
        self,
        user: User,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> DashboardSummaryResponse:
        income_query = self.db.query(func.sum(Income.amount)).filter(Income.owner_id == user.id)
        expense_query = self.db.query(func.sum(Expense.amount)).filter(Expense.owner_id == user.id)

        if start_date is not None:
            income_query = income_query.filter(Income.date >= start_date)
            expense_query = expense_query.filter(Expense.date >= start_date)
        if end_date is not None:
            income_query = income_query.filter(Income.date <= end_date)
            expense_query = expense_query.filter(Expense.date <= end_date)

        total_income = income_query.scalar() or 0.0
        total_expense = expense_query.scalar() or 0.0
        total_income_f = float(total_income)
        total_expense_f = float(total_expense)
        return DashboardSummaryResponse(
            total_income=total_income_f,
            total_expense=total_expense_f,
            net=total_income_f - total_expense_f,
        )
```

- [ ] **Step 3: Sanity import**

Run: `python -c "from app.services.dashboard import DashboardService; print(DashboardService)"`  
Expected: prints `<class 'app.services.dashboard.DashboardService'>` without ImportError.

## Task 3: Add Dashboard Router

**Files:**
- Create: `app/api/v1/routers/dashboard.py`

- [ ] **Step 1: Create dashboard router**

```python
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard import DashboardService

router = APIRouter()


@router.get("/", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    dashboard_service = DashboardService(db)
    return dashboard_service.get_summary(current_user, start_date, end_date)
```

- [ ] **Step 2: Sanity import**

Run: `python -c "from app.api.v1.routers import dashboard; print(dashboard.router)"`  
Expected: prints an `APIRouter(...)` repr without ImportError.

## Task 4: App Startup Smoke Check

**Files:**
- No code changes (verification only)

- [ ] **Step 1: Verify `main.py` imports succeed**

Run: `python -c "import main; print(main.app.title)"`  
Expected: prints `Expense Tracker API`.

- [ ] **Step 2: (Optional) Run server**

Run: `uvicorn main:app --reload`  
Expected: server starts; `/docs` shows `Income` and `Dashboard` tags/routes.

