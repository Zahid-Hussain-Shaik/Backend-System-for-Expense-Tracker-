from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.income import IncomeCreate, IncomeResponse, IncomeUpdate
from app.services.income import IncomeService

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
            current_user, start_date, end_date, category_id, keyword, skip, limit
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

