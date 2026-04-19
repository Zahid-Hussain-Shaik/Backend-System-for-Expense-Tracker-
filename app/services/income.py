
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.repositories.income import IncomeRepository
from app.repositories.category import CategoryRepository
from app.schemas.income import IncomeCreate, IncomeUpdate
from app.models.user import User
from app.models.income import Income

class IncomeService:
    def __init__(self, db: Session):
        self.income_repo = IncomeRepository(db)
        self.category_repo = CategoryRepository(db)

    def create_user_income(self, income_create: IncomeCreate, user: User) -> Income:
        category = self.category_repo.get_category_by_id(income_create.category_id)
        if not category or (category.owner_id != user.id and not category.is_default):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found or not accessible to user")
        return self.income_repo.create_income(income_create, user.id)

    def get_user_income(self, income_id: int, user: User) -> Income:
        income = self.income_repo.get_income(income_id, user.id)
        if not income:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Income not found")
        return income

    def get_all_user_incomes(self, user: User, skip: int = 0, limit: int = 100) -> List[Income]:
        return self.income_repo.get_all_incomes(user.id, skip, limit)

    def update_user_income(self, income_id: int, income_update: IncomeUpdate, user: User) -> Income:
        db_income = self.get_user_income(income_id, user) # Reuses logic for checking ownership
        if income_update.category_id:
            category = self.category_repo.get_category_by_id(income_update.category_id)
            if not category or (category.owner_id != user.id and not category.is_default):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found or not accessible to user")
        return self.income_repo.update_income(db_income, income_update)

    def delete_user_income(self, income_id: int, user: User):
        db_income = self.get_user_income(income_id, user) # Reuses logic for checking ownership
        self.income_repo.delete_income(db_income)

    def search_and_filter_user_incomes(
        self, user: User, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
        category_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> List[Income]:
        return self.income_repo.search_and_filter_incomes(user.id, start_date, end_date, category_id, keyword, skip, limit)
