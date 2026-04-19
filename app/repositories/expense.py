
from sqlalchemy.orm import Session
from app.models.expense import Expense
from app.schemas.expense import ExpenseCreate, ExpenseUpdate
from typing import List, Optional
from datetime import datetime

class ExpenseRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_expense(self, expense: ExpenseCreate, owner_id: int) -> Expense:
        db_expense = Expense(**expense.model_dump(), owner_id=owner_id)
        self.db.add(db_expense)
        self.db.commit()
        self.db.refresh(db_expense)
        return db_expense

    def get_expense(self, expense_id: int, owner_id: int) -> Expense | None:
        return self.db.query(Expense).filter(Expense.id == expense_id, Expense.owner_id == owner_id).first()

    def get_all_expenses(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[Expense]:
        return self.db.query(Expense).filter(Expense.owner_id == owner_id).offset(skip).limit(limit).all()

    def update_expense(self, db_expense: Expense, expense_update: ExpenseUpdate) -> Expense:
        update_data = expense_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_expense, key, value)
        self.db.add(db_expense)
        self.db.commit()
        self.db.refresh(db_expense)
        return db_expense

    def delete_expense(self, db_expense: Expense):
        self.db.delete(db_expense)
        self.db.commit()

    def search_and_filter_expenses(
        self, owner_id: int, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
        category_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> List[Expense]:
        query = self.db.query(Expense).filter(Expense.owner_id == owner_id)

        if start_date:
            query = query.filter(Expense.date >= start_date)
        if end_date:
            query = query.filter(Expense.date <= end_date)
        if category_id:
            query = query.filter(Expense.category_id == category_id)
        if keyword:
            query = query.filter(Expense.description.ilike(f"%{keyword}%"))

        return query.offset(skip).limit(limit).all()
