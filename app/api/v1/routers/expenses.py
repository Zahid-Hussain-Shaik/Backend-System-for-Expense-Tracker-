
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseResponse
from app.services.expense import ExpenseService
from app.db.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()

@router.post("/", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    expense_create: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    expense_service = ExpenseService(db)
    return expense_service.create_user_expense(expense_create, current_user)

@router.get("/", response_model=List[ExpenseResponse])
def get_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, gt=0, le=100),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    category_id: Optional[int] = Query(None),
    keyword: Optional[str] = Query(None)
):
    expense_service = ExpenseService(db)
    if any([start_date, end_date, category_id, keyword]):
        return expense_service.search_and_filter_user_expenses(current_user, start_date, end_date, category_id, keyword, skip, limit)
    return expense_service.get_all_user_expenses(current_user, skip, limit)

@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    expense_service = ExpenseService(db)
    return expense_service.get_user_expense(expense_id, current_user)

@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    expense_update: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    expense_service = ExpenseService(db)
    return expense_service.update_user_expense(expense_id, expense_update, current_user)

@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    expense_service = ExpenseService(db)
    expense_service.delete_user_expense(expense_id, current_user)
    return {"message": "Expense deleted successfully"}
