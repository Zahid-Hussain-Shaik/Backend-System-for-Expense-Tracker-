
from sqlalchemy.orm import Session
from app.models.income import Income
from app.schemas.income import IncomeCreate, IncomeUpdate
from typing import List, Optional
from datetime import datetime

class IncomeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_income(self, income: IncomeCreate, owner_id: int) -> Income:
        db_income = Income(**income.model_dump(), owner_id=owner_id)
        self.db.add(db_income)
        self.db.commit()
        self.db.refresh(db_income)
        return db_income

    def get_income(self, income_id: int, owner_id: int) -> Income | None:
        return self.db.query(Income).filter(Income.id == income_id, Income.owner_id == owner_id).first()

    def get_all_incomes(self, owner_id: int, skip: int = 0, limit: int = 100) -> List[Income]:
        return self.db.query(Income).filter(Income.owner_id == owner_id).offset(skip).limit(limit).all()

    def update_income(self, db_income: Income, income_update: IncomeUpdate) -> Income:
        update_data = income_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_income, key, value)
        self.db.add(db_income)
        self.db.commit()
        self.db.refresh(db_income)
        return db_income

    def delete_income(self, db_income: Income):
        self.db.delete(db_income)
        self.db.commit()

    def search_and_filter_incomes(
        self, owner_id: int, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
        category_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> List[Income]:
        query = self.db.query(Income).filter(Income.owner_id == owner_id)

        if start_date:
            query = query.filter(Income.date >= start_date)
        if end_date:
            query = query.filter(Income.date <= end_date)
        if category_id:
            query = query.filter(Income.category_id == category_id)
        if keyword:
            query = query.filter(Income.description.ilike(f"%{keyword}%"))

        return query.offset(skip).limit(limit).all()
