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

