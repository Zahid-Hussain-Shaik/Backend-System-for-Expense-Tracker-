
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.repositories.expense import ExpenseRepository
from app.repositories.category import CategoryRepository
from app.schemas.expense import ExpenseCreate, ExpenseUpdate
from app.models.user import User
from app.models.expense import Expense

class ExpenseService:
    def __init__(self, db: Session):
        self.expense_repo = ExpenseRepository(db)
        self.category_repo = CategoryRepository(db)

    def create_user_expense(self, expense_create: ExpenseCreate, user: User) -> Expense:
        category = self.category_repo.get_category_by_id(expense_create.category_id)
        if not category or (category.owner_id != user.id and not category.is_default):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found or not accessible to user")
        return self.expense_repo.create_expense(expense_create, user.id)

    def get_user_expense(self, expense_id: int, user: User) -> Expense:
        expense = self.expense_repo.get_expense(expense_id, user.id)
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
        return expense

    def get_all_user_expenses(self, user: User, skip: int = 0, limit: int = 100) -> List[Expense]:
        return self.expense_repo.get_all_expenses(user.id, skip, limit)

    def update_user_expense(self, expense_id: int, expense_update: ExpenseUpdate, user: User) -> Expense:
        db_expense = self.get_user_expense(expense_id, user) # Reuses logic for checking ownership
        if expense_update.category_id:
            category = self.category_repo.get_category_by_id(expense_update.category_id)
            if not category or (category.owner_id != user.id and not category.is_default):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category not found or not accessible to user")
        return self.expense_repo.update_expense(db_expense, expense_update)

    def delete_user_expense(self, expense_id: int, user: User):
        db_expense = self.get_user_expense(expense_id, user) # Reuses logic for checking ownership
        self.expense_repo.delete_expense(db_expense)

    def search_and_filter_user_expenses(
        self, user: User, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None,
        category_id: Optional[int] = None, keyword: Optional[str] = None, skip: int = 0, limit: int = 100
    ) -> List[Expense]:
        return self.expense_repo.search_and_filter_expenses(user.id, start_date, end_date, category_id, keyword, skip, limit)
